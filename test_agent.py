import asyncio
import json
import os
from openai import AsyncOpenAI
from openreward import AsyncOpenReward


async def test_with_openai():
    or_client = AsyncOpenReward()
    oai_client = AsyncOpenAI()

    MODEL_NAME = "gpt-5.2"
    ENV_NAME = "pegjumpenvironment"
    SPLIT = "test"
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    environment = or_client.environments.get(
        name=ENV_NAME,
        base_url="http://localhost:8080"
    )
    tasks = await environment.list_tasks(split=SPLIT)

    # Define tools manually with correct schema
    tools = [{
        "type": "function",
        "name": "jump",
        "description": "Jump a peg from one hole to another. The peg jumps over an adjacent peg into an empty hole, removing the jumped peg.",
        "parameters": {
            "type": "object",
            "properties": {
                "from_hole": {
                    "type": "integer",
                    "description": "Hole number to jump from"
                },
                "to_hole": {
                    "type": "integer",
                    "description": "Hole number to jump to"
                }
            },
            "required": ["from_hole", "to_hole"],
            "additionalProperties": False
        }
    }]

    print(f"Found {len(tasks)} tasks")

    for task in tasks[:1]:  # Test first task
        print(f"\nTesting task: {task['id']}")
        async with environment.session(
            task=task,
            secrets={"openai_api_key": OPENAI_API_KEY}
        ) as session:
            prompt = await session.get_prompt()
            input_list = [{"role": "user", "content": prompt[0].text}]
            finished = False
            turn = 0

            while not finished and turn < 20:
                turn += 1
                print(f"\n--- Turn {turn} ---")

                # Use responses.create(), NOT chat.completions.create()
                response = await oai_client.responses.create(
                    model=MODEL_NAME,
                    tools=tools,
                    input=input_list  # Use 'input', NOT 'messages'
                )

                # Response has 'output', NOT 'choices'
                input_list += response.output

                for item in response.output:
                    if item.type == "function_call":
                        tool_result = await session.call_tool(
                            item.name,
                            json.loads(str(item.arguments))
                        )

                        finished = tool_result.finished

                        input_list.append({
                            "type": "function_call_output",
                            "call_id": item.call_id,
                            "output": tool_result.blocks[0].text
                        })

                        print(f"Tool: {item.name}")
                        print(f"Args: {item.arguments}")
                        print(f"Reward: {tool_result.reward:.3f}")
                        print(f"Output: {tool_result.blocks[0].text}")

                        if tool_result.finished:
                            print('\nFINISHED!')
                            break


if __name__ == "__main__":
    asyncio.run(test_with_openai())
