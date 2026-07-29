# PegJump

[![OpenReward Environment](https://img.shields.io/badge/%E2%AD%90%20OpenReward-Environment-f7e6cc)](https://openreward.ai/GeneralReasoning/PegJump)

## Description

**PegJump** is an environment for evaluating agents on strategic planning and sequential reasoning. This environment wraps the PegJump implementation from [TextArena](https://github.com/LeonGuertler/TextArena), a framework for text-based game environments.

## Capabilities

- Strategic long-term planning
- Sequential move optimization
- Spatial reasoning on board configurations
- Backtracking and alternative path exploration

## Compute Requirements

PegJump does not require a sandbox. It has minimal compute requirements.

## License

[MIT](https://github.com/LeonGuertler/TextArena/blob/main/LICENSE).

## Tasks

There are two splits: train (150 tasks) and test (150 tasks). Each split contains 50 tasks across each of 3 variants:

- **PegJump-v0**
- **PegJump-v0-train**
- **PegJump-v0-raw**

Each task is seeded for reproducibility.

## Reward Structure

This is a sparse reward environment. TextArena's PegJump reward is already in `[0.0, 1.0]` and is passed through unchanged: solving the board down to a single peg scores `1.0`, and every other terminal outcome (no moves left or an invalid move) scores the fraction of pegs removed so far. Intermediate moves score `0.0`.

We do not use LLM graders for this environment; reward is determined programmatically.

## Data

Game state is generated procedurally by the TextArena engine using seeded randomness. No external data files are required.

## Tools

Agents are given a single tool:

- `jump(from_hole, to_hole)`: Jump a peg from one hole to another. The peg jumps over an adjacent peg into an empty hole, removing the jumped peg.

## Time Horizon

PegJump is a multi-turn environment.

## Environment Difficulty

This environment presents moderate to challenging difficulty, requiring agents to plan sequences of moves that lead to optimal final configurations with minimal remaining pegs.

## Other Environment Requirements

There are no further environment requirements; PegJump works out of the box without any secrets or API keys.

## Safety

Agents in PegJump interact only with a puzzle game and have no access to external systems, the internet, or sensitive data. The environment does not present safety risks.

## Citations

```bibtex
@software{textarena2024,
  author    = {Guertler, Leon and Banting, Wilfried and Pignatelli, Eduardo},
  title     = {TextArena},
  year      = {2024},
  publisher = {GitHub},
  url       = {https://github.com/LeonGuertler/TextArena}
}
```
