"""
Simple test script for the BlogBoard API

Run this after starting the server to test all endpoints.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint"""
    print("\n🔍 Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200


def test_get_domains():
    """Test get domains endpoint"""
    print("\n🔍 Testing get domains...")
    response = requests.get(f"{BASE_URL}/domains")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data['domains'])} domains")
    assert response.status_code == 200


def test_get_stats():
    """Test get statistics endpoint"""
    print("\n🔍 Testing get statistics...")
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200


def test_get_all_blogs():
    """Test get all blogs endpoint"""
    print("\n🔍 Testing get all blogs...")
    response = requests.get(f"{BASE_URL}/blogs")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['total']} total blogs")
    if data['blogs']:
        print(f"First blog: {data['blogs'][0]['title']}")
    assert response.status_code == 200


def test_get_blogs_by_domain():
    """Test get blogs by domain endpoint"""
    print("\n🔍 Testing get blogs by domain (ml)...")
    response = requests.get(f"{BASE_URL}/blogs/ml")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['total']} ML blogs")
    assert response.status_code == 200


def test_get_single_blog():
    """Test get single blog endpoint"""
    print("\n🔍 Testing get single blog...")
    
    # First get a list of blogs to find a slug
    response = requests.get(f"{BASE_URL}/blogs?limit=1")
    data = response.json()
    
    if data['blogs']:
        blog = data['blogs'][0]
        domain = blog['category']
        slug = blog['id'].split('/')[-1].replace('.md', '')
        
        print(f"Fetching blog: {domain}/{slug}")
        response = requests.get(f"{BASE_URL}/blog/{domain}/{slug}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Title: {data['metadata']['title']}")
            print(f"Content length: {len(data['content'])} characters")
            print(f"Content preview: {data['content'][:200]}...")
        else:
            print(f"Error: {response.json()}")
    else:
        print("No blogs found to test with")


def test_generate_blog_dry_run():
    """Test blog generation in dry-run mode"""
    print("\n🔍 Testing blog generation (dry-run)...")
    
    payload = {
        "topic": "Test Article - API Testing",
        "domain": "ml",
        "subtopics": "testing, validation",
        "dry_run": True
    }
    
    print(f"Payload: {json.dumps(payload, indent=2)}")
    response = requests.post(f"{BASE_URL}/generate", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200


def test_generate_blog_real():
    """Test real blog generation (WARNING: Uses LLM API)"""
    print("\n🔍 Testing REAL blog generation...")
    print("⚠️  This will use your Groq API credits!")
    
    user_input = input("Continue? (yes/no): ")
    if user_input.lower() != "yes":
        print("Skipped real generation test")
        return
    
    payload = {
        "topic": "API Testing in Machine Learning",
        "domain": "ml",
        "subtopics": "unit tests, integration tests",
        "dry_run": False
    }
    
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print("Generating... (this may take 30-60 seconds)")
    
    start_time = time.time()
    response = requests.post(f"{BASE_URL}/generate", json=payload, timeout=120)
    elapsed = time.time() - start_time
    
    print(f"Status: {response.status_code}")
    print(f"Time taken: {elapsed:.2f} seconds")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            print(f"\n✅ Blog generated successfully!")
            print(f"Title: {data['article']['title']}")
            print(f"Slug: {data['article']['slug']}")
    else:
        print(f"\n❌ Generation failed")


def main():
    """Run all tests"""
    print("=" * 60)
    print("BlogBoard API Test Suite")
    print("=" * 60)
    print(f"Testing API at: {BASE_URL}")
    print("Make sure the server is running!")
    print("=" * 60)
    
    try:
        # Basic tests
        test_health()
        test_get_domains()
        test_get_stats()
        test_get_all_blogs()
        test_get_blogs_by_domain()
        test_get_single_blog()
        
        # Generation tests
        test_generate_blog_dry_run()
        test_generate_blog_real()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("Make sure the server is running:")
        print("  python -m uvicorn backend.main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
