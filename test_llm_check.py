"""
Test script to verify LLM client functionality and fallback reasoning engine.
"""

import sys
import logging
from agent.core.llm_client import LLMClient

def test_llm():
    logging.basicConfig(level=logging.INFO)
    print("=" * 60)
    print("TESTING LLM CLIENT INTEGRATION & REASONING ENGINE")
    print("=" * 60)

    # Test 1: Fallback / Autonomous Reasoning Engine
    client = LLMClient(provider="rule_engine")
    prompt = "PLANNING: Enhance the app architecture, add validation and better error handling, and improve note search and organization."
    print("\nSending Planning Request to LLM Client...")
    response = client.generate(prompt=prompt, system_instruction="You are a Principal AI Agent.")

    print("\n--- LLM / REASONING ENGINE RESPONSE ---")
    print(response)
    print("----------------------------------------")

    if response and ("tasks" in response or "goal" in response or "Autonomous reasoning complete" in response):
        print("\n[OK] LLM Client Test PASSED! Response generated successfully.")
    else:
        print("\n[FAIL] Test failed: response empty.")

if __name__ == "__main__":
    test_llm()
