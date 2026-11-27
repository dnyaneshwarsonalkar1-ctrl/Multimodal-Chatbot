import os
import sys
from dotenv import load_dotenv

load_dotenv('backend/.env')
key = os.getenv('GEMINI_API_KEY', '').strip()
print(f"API key loaded: {bool(key)}, prefix: {key[:4]}", flush=True)

from google import genai

client = genai.Client(api_key=key)

for m in [
    'gemini-2.5-flash-lite',
    'gemini-flash-latest',
    'gemini-pro-latest',
    'gemini-3-flash-preview',
    'gemini-3.1-pro-preview',
    'gemini-2.5-flash',
    'gemini-2.5-pro'
]:
    print(f"Testing model: {m} ...", flush=True)
    try:
        res = client.models.generate_content(model=m, contents="Say 'ok'")
        print(f"--> SUCCESS: {m} returned: {res.text.strip()}", flush=True)
        break
    except Exception as e:
        print(f"--> FAIL {m}: {e}", flush=True)
