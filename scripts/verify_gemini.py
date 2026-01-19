"""Verification script for Gemini Provider."""
import asyncio
import os
from dotenv import load_dotenv
from services.gemini_provider.provider import GeminiProvider
from src.shared.providers.types import LLMRequest

async def main():
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment!")
        return

    print(f"✅ Found GEMINI_API_KEY (Length: {len(api_key)})")
    
    try:
        print("🔄 Initializing Gemini Provider...")
        provider = GeminiProvider()
        
        print("🔄 Sending test prompt...")
        request = LLMRequest(
            prompt="Hello! Are you ready to be an AI Employee? Reply with 'Yes, I am ready!' if you work.",
            max_tokens=50
        )
        
        response = await provider.generate(request)
        
        print("\n🎉 RESPONSE RECEIVED:")
        print("-" * 40)
        print(response.text)
        print("-" * 40)
        
        if "ready" in response.text.lower():
            print("✅ Gemini Provider is WORKING!")
        else:
            print("⚠️  Response received but content was unexpected.")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())

