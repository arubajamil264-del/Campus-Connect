
import asyncio


# Demo Provider One
async def fetch_provider_one() -> list[str]:

    print("Fetching opportunities from Demo Provider One...")

    await asyncio.sleep(2)

    return ["AI Hackathon", "Python Workshop"]


# Demo Provider Two
async def fetch_provider_two() -> list[str]:

    print("Fetching opportunities from Demo Provider Two...")

    await asyncio.sleep(2)

    return ["AI Internship"]


# Fetch from both providers concurrently
async def fetch_all_providers() -> list[list[str]]:

    results = await asyncio.gather(
        fetch_provider_one(),
        fetch_provider_two()
    )

    return results


# Run the asynchronous function
if __name__ == "__main__":

    results = asyncio.run(fetch_all_providers())

    print("\nAll fetched opportunities:")

    for provider_results in results:
        for opportunity in provider_results:
            print(opportunity)
