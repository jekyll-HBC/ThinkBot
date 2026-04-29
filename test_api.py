#!/usr/bin/env python3
"""Test DeepSeek API connection"""
import os
import sys

try:
    import openai
    print("[OK] openai module imported")
except ImportError as e:
    print(f"[FAIL] Failed to import openai: {e}")
    sys.exit(1)

# Check API key
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    print("[FAIL] DEEPSEEK_API_KEY not set")
    sys.exit(1)
print(f"[OK] API key found: {api_key[:10]}...")

# Test connection
print("\nTesting API connection...")
try:
    client = openai.OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
        timeout=30.0,
    )
    print("[OK] Client created")

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": "Say 'test' in JSON format"}],
        temperature=0.0,
        max_tokens=50,
        response_format={"type": "json_object"},
    )
    print("[OK] API call successful")
    print(f"Response: {response.choices[0].message.content}")

except Exception as e:
    print(f"[FAIL] API call failed: {type(e).__name__}")
    print(f"  Error: {e}")

    # Try to get more details
    if hasattr(e, '__cause__'):
        print(f"  Cause: {e.__cause__}")

    sys.exit(1)

print("\n[OK] All tests passed!")
