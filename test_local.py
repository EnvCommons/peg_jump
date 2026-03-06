import asyncio
from openreward import AsyncOpenReward


async def test_locally():
    client = AsyncOpenReward()

    # Connect to local server
    env = client.environments.get(
        name="pegjumpenvironment",
        base_url="http://localhost:8080"
    )

    # Get tasks
    tasks = await env.list_tasks(split="test")
    print(f"Found {len(tasks)} tasks")

    example_task = tasks[0]
    print(f"Testing task: {example_task['id']}")

    # Test with session
    async with env.session(task=example_task) as session:
        # Test prompt generation
        prompt = await session.get_prompt()
        print(f"\nPrompt:\n{prompt[0].text}\n")

        # Test tool call - jump from hole 4 to hole 1
        print("Testing jump(from_hole=4, to_hole=1)...")
        result = await session.call_tool("jump", {"from_hole": 4, "to_hole": 1})
        print(f"Reward: {result.reward}")
        print(f"Finished: {result.finished}")
        print(f"Output: {result.blocks[0].text}")
        print(f"Metadata: {result.metadata}")

        print("\n✓ Test PASSED")


if __name__ == "__main__":
    asyncio.run(test_locally())
