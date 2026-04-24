"""
Quick diagnostic script to help troubleshoot 404 errors
"""

import sys
from pathlib import Path
import json

print("=" * 60)
print("BlogBoard 404 Diagnostic Tool")
print("=" * 60)

# Check 1: Project structure
print("\n1. Checking project structure...")
project_root = Path(__file__).parent
backend_dir = project_root / "backend"
web_dir = project_root / "blogboard" / "web"
blogs_dir = web_dir / "blogs"

if backend_dir.exists():
    print("   ✅ backend/ directory exists")
else:
    print("   ❌ backend/ directory NOT found")

if web_dir.exists():
    print("   ✅ blogboard/web/ directory exists")
else:
    print("   ❌ blogboard/web/ directory NOT found")

if blogs_dir.exists():
    print("   ✅ blogboard/web/blogs/ directory exists")
else:
    print("   ❌ blogboard/web/blogs/ directory NOT found")

# Check 2: Blog files
print("\n2. Checking for blog files...")
domains = ["ml", "dl", "nlp", "cv", "genai", "statistics", "ainews"]
total_blogs = 0

for domain in domains:
    domain_dir = blogs_dir / domain
    if domain_dir.exists():
        articles_json = domain_dir / "articles.json"
        if articles_json.exists():
            try:
                with open(articles_json, 'r', encoding='utf-8') as f:
                    articles = json.load(f)
                count = len(articles)
                total_blogs += count
                if count > 0:
                    print(f"   ✅ {domain}: {count} blog(s)")
                else:
                    print(f"   ⚠️  {domain}: 0 blogs (empty)")
            except Exception as e:
                print(f"   ❌ {domain}: Error reading articles.json - {e}")
        else:
            print(f"   ⚠️  {domain}: articles.json not found")
    else:
        print(f"   ⚠️  {domain}: directory not found")

print(f"\n   Total blogs found: {total_blogs}")

# Check 3: Backend files
print("\n3. Checking backend files...")
backend_files = [
    "backend/main.py",
    "backend/services/blog_service.py",
    "backend/services/generation_service.py",
    "backend/requirements.txt"
]

for file_path in backend_files:
    if (project_root / file_path).exists():
        print(f"   ✅ {file_path}")
    else:
        print(f"   ❌ {file_path} NOT found")

# Check 4: Test API connection
print("\n4. Testing API connection...")
try:
    import requests
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code == 200:
            print("   ✅ API is running and responding")
            print(f"      Response: {response.json()}")
        else:
            print(f"   ⚠️  API responded with status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to API at http://localhost:8000")
        print("      → Start the server with: start_api.bat")
    except requests.exceptions.Timeout:
        print("   ❌ API connection timeout")
except ImportError:
    print("   ⚠️  'requests' module not installed (skipping API test)")
    print("      Install with: pip install requests")

# Check 5: Environment
print("\n5. Checking environment...")
env_file = project_root / ".env"
if env_file.exists():
    print("   ✅ .env file exists")
    # Check for required keys
    with open(env_file, 'r') as f:
        env_content = f.read()
        if "GROQ_API_KEY" in env_content or "llm__api_key" in env_content:
            print("   ✅ GROQ_API_KEY found in .env")
        else:
            print("   ⚠️  GROQ_API_KEY not found in .env")
else:
    print("   ❌ .env file NOT found")

# Recommendations
print("\n" + "=" * 60)
print("RECOMMENDATIONS:")
print("=" * 60)

if total_blogs == 0:
    print("\n⚠️  No blogs found!")
    print("   Generate a test blog:")
    print("   python blogboard/run.py --domain ml --topic \"Test Article\"")

print("\n📚 If you're getting 404 errors:")
print("   1. Make sure API is running: start_api.bat")
print("   2. Check correct URL: http://localhost:8000/health")
print("   3. Generate blogs if none exist (see above)")
print("   4. Check logs for specific error messages")

print("\n🔗 Useful URLs:")
print("   API Health: http://localhost:8000/health")
print("   API Docs: http://localhost:8000/docs")
print("   Get Blogs: http://localhost:8000/blogs")

print("\n" + "=" * 60)
