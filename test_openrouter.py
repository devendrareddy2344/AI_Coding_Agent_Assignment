"""
Test script to verify OpenRouter integration with provided API key.
"""

import os
import logging
from agent.core.llm_client import LLMClient

def test_openrouter():
    logging.basicConfig(level=logging.INFO)
    print("=" * 80)
    print("TESTING OPENROUTER INTEGRATION")
    print("=" * 80)

    # Set the OpenRouter API key from environment variable
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    if not api_key:
        print("ERROR: OPENROUTER_API_KEY environment variable not set")
        print("Please set it using: set OPENROUTER_API_KEY=your_api_key_here")
        return
    
    # Test with OpenRouter using a cost-effective model
    client = LLMClient(provider="openrouter", api_key=api_key, model="openai/gpt-4o-mini")
    
    test_prompt = "PLANNING: Enhance the app architecture, add validation and better error handling, and improve note search and organization."
    
    print(f"\nProvider: OpenRouter")
    print(f"Model: {client.model}")
    print(f"API Key: {api_key[:20]}... (set)")
    print(f"\nSending test prompt: {test_prompt[:60]}...")
    
    try:
        response = client.generate(
            prompt=test_prompt,
            system_instruction="You are a Principal AI Agent that creates structured execution plans."
        )
        
        print("\n--- OPENROUTER RESPONSE ---")
        print(response)
        print("---------------------------")
        
        if response and len(response) > 100:
            print("\n[OK] OpenRouter integration successful!")
            print(f"Response length: {len(response)} characters")
        else:
            print("\n[WARN] Response received but seems incomplete")
            
    except Exception as e:
        print(f"\n[ERROR] OpenRouter test failed: {e}")
        print("Falling back to heuristic reasoning...")

if __name__ == "__main__":
    test_openrouter()
