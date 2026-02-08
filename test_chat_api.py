import asyncio
import json
from uuid import uuid4

async def test_chat_endpoint():
    """
    Test the chat endpoint functionality.
    This test simulates what the AI agent does when processing natural language commands.
    """
    import httpx

    # Generate a test user ID (normally this would come from authentication)
    test_user_id = str(uuid4())
    print(f"Testing with user ID: {test_user_id}")

    # Test the chat endpoint with a sample request
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # First, try to make a request without proper authentication to see the error
        try:
            response = await client.post(
                f"/api/v1/{test_user_id}/chat",
                json={"message": "Hello, test message"},
                headers={"Authorization": "Bearer invalid-token"}
            )
            print(f"Response status: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error making request: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat_endpoint())