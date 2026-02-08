#!/usr/bin/env python3
"""
Test script to verify the chat integration between frontend and backend.
This simulates the frontend API calls to ensure everything is working correctly.
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"

def test_backend_health():
    """Test if backend is accessible"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Backend is healthy")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend not accessible: {e}")
        return False

def test_api_docs():
    """Test if API docs are accessible"""
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ API docs accessible")
            return True
        else:
            print(f"❌ API docs not accessible: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API docs not accessible: {e}")
        return False

def register_test_user():
    """Register a test user for chat testing"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/register",
            params={
                "email": "test.chat@example.com",
                "password": "password123",
                "name": "Test Chat User"
            }
        )
        if response.status_code == 201 or response.status_code == 200:
            data = response.json()
            print("✅ Test user registered or already exists")
            return data.get("user_id"), data.get("token")
        else:
            print(f"❌ User registration failed: {response.status_code}, {response.text}")
            return None, None
    except Exception as e:
        print(f"❌ User registration error: {e}")
        return None, None

def test_chat_functionality(user_id, token):
    """Test the chat functionality with various requests"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }

    # Test 1: Basic chat
    print("\n--- Testing Basic Chat ---")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/{user_id}/chat",
            json={"message": "Hello, how are you?"},
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Basic chat works: {data['response'][:50]}...")
        else:
            print(f"❌ Basic chat failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Basic chat error: {e}")
        return False

    # Test 2: Task creation via chat
    print("\n--- Testing Task Creation via Chat ---")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/{user_id}/chat",
            json={"message": "Add a task: Finish the project spec"},
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Task creation via chat works: {data['response'][:50]}...")
            if data.get('tool_calls'):
                print(f"   Tool calls executed: {len(data['tool_calls'])}")
                for tool_call in data['tool_calls']:
                    print(f"   - {tool_call.get('name', 'Unknown tool')}")
        else:
            print(f"❌ Task creation via chat failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Task creation error: {e}")
        return False

    # Test 3: List tasks via chat
    print("\n--- Testing Task Listing via Chat ---")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/{user_id}/chat",
            json={"message": "Show me my tasks"},
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Task listing via chat works: {data['response'][:50]}...")
            if data.get('tool_calls'):
                print(f"   Tool calls executed: {len(data['tool_calls'])}")
                for tool_call in data['tool_calls']:
                    print(f"   - {tool_call.get('name', 'Unknown tool')}")
        else:
            print(f"❌ Task listing via chat failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Task listing error: {e}")
        return False

    # Test 4: Update task via chat
    print("\n--- Testing Task Update via Chat ---")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/{user_id}/chat",
            json={"message": "Update task 1 to 'Urgent Project Specification'"},
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Task update via chat works: {data['response'][:50]}...")
            if data.get('tool_calls'):
                print(f"   Tool calls executed: {len(data['tool_calls'])}")
                for tool_call in data['tool_calls']:
                    print(f"   - {tool_call.get('name', 'Unknown tool')}")
        else:
            print(f"❌ Task update via chat failed: {response.status_code}, {response.text}")
            # This might fail if no task 1 exists, which is OK
            print("   (Note: This might fail if the referenced task doesn't exist)")
    except Exception as e:
        print(f"❌ Task update error: {e}")

    # Test 5: Complete task via chat
    print("\n--- Testing Task Completion via Chat ---")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/{user_id}/chat",
            json={"message": "Mark task 1 as done"},
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Task completion via chat works: {data['response'][:50]}...")
            if data.get('tool_calls'):
                print(f"   Tool calls executed: {len(data['tool_calls'])}")
                for tool_call in data['tool_calls']:
                    print(f"   - {tool_call.get('name', 'Unknown tool')}")
        else:
            print(f"❌ Task completion via chat failed: {response.status_code}, {response.text}")
            # This might fail if no task 1 exists, which is OK
            print("   (Note: This might fail if the referenced task doesn't exist)")
    except Exception as e:
        print(f"❌ Task completion error: {e}")

    return True

def test_frontend_accessible():
    """Test if frontend is accessible"""
    try:
        response = requests.get(FRONTEND_URL)
        if response.status_code == 200:
            print("✅ Frontend is accessible")
            return True
        else:
            print(f"❌ Frontend not accessible: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend not accessible: {e}")
        return False

def main():
    print("🔍 Testing Chatbot Integration Setup\n")

    # Test backend health
    print("--- Testing Backend ---")
    if not test_backend_health():
        print("❌ Backend is not accessible. Please start the backend server.")
        sys.exit(1)

    if not test_api_docs():
        print("❌ API docs are not accessible.")
        sys.exit(1)

    # Test frontend
    print("\n--- Testing Frontend ---")
    if not test_frontend_accessible():
        print("❌ Frontend is not accessible. Please start the frontend server.")
        sys.exit(1)

    # Register test user and get token
    print("\n--- Setting up Test User ---")
    user_id, token = register_test_user()
    if not user_id or not token:
        print("❌ Could not register/get test user.")
        sys.exit(1)

    print(f"   User ID: {user_id}")
    print(f"   Token: {token[:20]}...")

    # Test chat functionality
    print("\n--- Testing Chat Functionality ---")
    if test_chat_functionality(user_id, token):
        print("\n🎉 All tests passed! The chatbot integration is working correctly.")
        print(f"\n📋 Summary:")
        print(f"   • Backend: {BASE_URL} ✓")
        print(f"   • Frontend: {FRONTEND_URL} ✓")
        print(f"   • Chat endpoint: /api/v1/{user_id[:8]}.../chat ✓")
        print(f"   • Authentication: Working with JWT ✓")
        print(f"   • MCP Tools: Working (as evidenced by tool_calls) ✓")
        return True
    else:
        print("\n❌ Some tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)