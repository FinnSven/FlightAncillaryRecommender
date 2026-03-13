import os
import google.generativeai as genai
from dotenv import load_dotenv
import time

# Load env vars
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

print(f"API Key found: {bool(api_key)}")
print(f"Model: {model_name}")

if not api_key:
    print("❌ No API Key!")
    exit(1)

genai.configure(api_key=api_key)
model = genai.GenerativeModel(model_name)

print("Sending request to Gemini...")
start = time.time()
try:
    response = model.generate_content("Hello! Are you working? Reply with 'Yes, I am working!'")
    print(f"Response received in {time.time() - start:.2f}s")
    print(f"Output: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")
