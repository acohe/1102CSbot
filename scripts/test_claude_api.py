"""Test Claude API access and available models."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config.development import settings
import anthropic

print("=" * 80)
print("CLAUDE API ACCESS TEST")
print("=" * 80)

# Check API key is loaded
print("\n1. Checking API Key...")
api_key = settings.ANTHROPIC_API_KEY
if api_key:
    masked_key = api_key[:10] + "..." + api_key[-4:]
    print(f"   ✓ API Key loaded: {masked_key}")
else:
    print("   ✗ API Key not found!")
    sys.exit(1)

# Initialize client
print("\n2. Initializing Anthropic Client...")
try:
    client = anthropic.Anthropic(api_key=api_key)
    print("   ✓ Client initialized")
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

# Test different model names
print("\n3. Testing Model Access...")
print("-" * 80)

models_to_test = [
    "claude-3-5-sonnet-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-sonnet-20240229",
    "claude-3-opus-20240229",
    "claude-3-haiku-20240307",
    "claude-2.1",
    "claude-2.0",
]

for model in models_to_test:
    print(f"\nTesting: {model}")
    try:
        response = client.messages.create(
            model=model,
            max_tokens=50,
            messages=[{"role": "user", "content": "Say 'Hello'"}]
        )
        print(f"   ✓ SUCCESS! Response: {response.content[0].text}")
        print(f"   Model ID: {response.model}")
        print(f"   Usage: {response.usage}")
        break  # Found working model, stop testing
    except anthropic.NotFoundError as e:
        print(f"   ✗ 404 Not Found - Model not available")
    except anthropic.AuthenticationError as e:
        print(f"   ✗ Authentication Error: {e}")
    except anthropic.PermissionDeniedError as e:
        print(f"   ✗ Permission Denied: {e}")
    except anthropic.APIError as e:
        print(f"   ✗ API Error: {e}")
    except Exception as e:
        print(f"   ✗ Unexpected Error: {e}")

print("\n" + "=" * 80)
print("API TEST COMPLETE")
print("=" * 80)
