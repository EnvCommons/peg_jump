import textarena as ta
import re
from typing import List
from pydantic import BaseModel
from openreward.environments import Environment, JSONObject, ToolOutput, TextBlock, tool


class TaskSpec(BaseModel):
    id: str
    env_id: str
    seed: int
    variant: str = ""


class JumpParams(BaseModel, extra="forbid"):
    from_hole: int
    to_hole: int


class PegJumpEnvironment(Environment):
    GAME_NAME = "PegJump"
    VARIANTS = ["PegJump-v0", "PegJump-v0-train", "PegJump-v0-raw"]
    NUM_TASKS_PER_VARIANT = 50

    def __init__(self, task_spec, secrets={}):
        super().__init__(task_spec)
        self.config = TaskSpec.model_validate(task_spec)
        self.ta_env = ta.make(env_id=self.config.env_id)
        self.game_done = False
        self.turn_count = 0

    @classmethod
    def list_splits(cls):
        return ["train", "test"]

    @classmethod
    def list_tasks(cls, split):
        tasks = []
        for variant_id in cls.VARIANTS:
            for seed_idx in range(cls.NUM_TASKS_PER_VARIANT):
                seed = seed_idx if split == "train" else seed_idx + 10000
                tasks.append({
                    "id": f"{variant_id}_seed{seed}",
                    "env_id": variant_id,
                    "seed": seed,
                    "variant": variant_id
                })
        return tasks

    def _format_observation(self, observation) -> str:
        if isinstance(observation, str):
            match = None
            for m in re.finditer(r'^\[(?!GAME\])[^\]]+\].*$', observation, re.MULTILINE):
                match = m
            if match:
                return observation[match.end():].lstrip('\n')
            return observation
        if isinstance(observation, list):
            if not observation:
                return ""
            last = observation[-1]
            if isinstance(last, tuple) and len(last) >= 2:
                return str(last[1])
            return str(last)
        return str(observation)

    async def get_prompt(self):
        self.ta_env.reset(num_players=1, seed=self.config.seed)
        _, obs = self.ta_env.get_observation()
        obs_text = self._format_observation(obs)
        prompt = f"You are playing Peg Jump (Peg Solitaire).\n\n{obs_text}\n\nUse the jump tool to move a peg. A peg jumps over an adjacent peg into an empty hole, removing the jumped peg.\nGoal: Leave as few pegs as possible (ideally just one)."
        return [TextBlock(text=prompt)]

    @tool
    async def jump(self, params: JumpParams) -> ToolOutput:
        """Jump a peg from one hole to another. The peg jumps over an adjacent peg into an empty hole, removing the jumped peg."""
        if self.game_done:
            return ToolOutput(
                blocks=[TextBlock(text="Game is already over.")],
                metadata={"error": "game_finished"},
                reward=0.0,
                finished=True
            )

        action = f"[{params.from_hole} {params.to_hole}]"
        done, info = self.ta_env.step(action=action)
        self.turn_count += 1

        if done:
            self.game_done = True
            rewards, game_info = self.ta_env.close()
            # TextArena's PegJump already returns a reward in [0, 1] (1.0 when
            # solved to one peg, otherwise a continuous fraction of the pegs
            # removed), so pass it through unchanged rather than remapping an
            # already-normalised value through (raw + 1) / 2, which compressed
            # every outcome into [0.5, 1.0].
            reward = rewards.get(0, 0.0) if isinstance(rewards, dict) else float(rewards)
            reason = ""
            if isinstance(game_info, dict) and 0 in game_info:
                reason = game_info[0].get("reason", "")
            summary = f"Game Over! Reward: {reward:.2f}"
            if reason:
                summary += f"\n{reason}"
            return ToolOutput(
                blocks=[TextBlock(text=summary)],
                metadata={"turn": self.turn_count, "reward": reward},
                reward=reward,
                finished=True
            )

        _, obs = self.ta_env.get_observation()
        obs_text = self._format_observation(obs)
        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            metadata={"turn": self.turn_count},
            reward=0.0,
            finished=False
        )
