"""
Test script to verify your .env file is loaded correctly
Run this first to make sure everything is set up!
"""

import os
from dotenv import load_dotenv

# Load the .env file
load_dotenv()

# Check if the API key is loaded
groq_key = os.getenv("GROQ_API_KEY")

print("=" * 60)
print("GROQ API KEY CHECK")
print("=" * 60)

if groq_key:
    print("✅ SUCCESS! GROQ_API_KEY is loaded")
    print(f"✅ Key starts with: {groq_key[:10]}...")
    print("\nYou're ready to run the interactive fiction engine!")
    print("Run: python example_usage_groq.py")
else:
    print("❌ ERROR! GROQ_API_KEY not found")
    print("\nMake sure your .env file contains:")
    print("GROQ_API_KEY=your_actual_key_here")
    print("\nAnd it's in the same directory as your Python files")

print("=" * 60)