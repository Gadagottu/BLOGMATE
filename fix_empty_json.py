"""
Fix empty or corrupted articles.json files
"""

import json
from pathlib import Path

# Define all domains
domains = ["ml", "dl", "nlp", "cv", "genai", "statistics", "ainews"]

# Base directory
blogs_dir = Path("blogboard/web/blogs")

print("=" * 60)
print("Fixing Empty JSON Files")
print("=" * 60)

for domain in domains:
    domain_dir = blogs_dir / domain
    articles_file = domain_dir / "articles.json"
    
    # Create domain directory if it doesn't exist
    if not domain_dir.exists():
        domain_dir.mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {domain_dir}")
    
    # Check if articles.json exists and is valid
    if not articles_file.exists():
        # Create new empty array
        with open(articles_file, 'w', encoding='utf-8') as f:
            json.dump([], f, indent=2)
        print(f"✅ Created: {articles_file}")
    else:
        # Try to read and validate
        try:
            with open(articles_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    # Empty file, write empty array
                    with open(articles_file, 'w', encoding='utf-8') as f:
                        json.dump([], f, indent=2)
                    print(f"✅ Fixed empty file: {articles_file}")
                else:
                    # Try to parse
                    data = json.loads(content)
                    if not isinstance(data, list):
                        # Not an array, fix it
                        with open(articles_file, 'w', encoding='utf-8') as f:
                            json.dump([], f, indent=2)
                        print(f"✅ Fixed invalid format: {articles_file}")
                    else:
                        print(f"✓  Valid: {articles_file} ({len(data)} articles)")
        except json.JSONDecodeError as e:
            # Corrupted JSON, recreate
            with open(articles_file, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=2)
            print(f"✅ Fixed corrupted file: {articles_file}")
        except Exception as e:
            print(f"❌ Error with {articles_file}: {e}")

print("\n" + "=" * 60)
print("Done! All articles.json files are now valid.")
print("=" * 60)
