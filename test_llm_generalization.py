"""
Test script to verify LLM client generalization capabilities
with different types of prompts.
"""

import sys
import logging
from agent.core.llm_client import LLMClient

def test_generalization():
    logging.basicConfig(level=logging.INFO)
    print("=" * 80)
    print("TESTING LLM CLIENT GENERALIZATION CAPABILITIES")
    print("=" * 80)

    client = LLMClient(provider="rule_engine")

    test_prompts = [
        "PLANNING: Enhance the app architecture, add validation and better error handling, and improve note search and organization.",
        "PLANNING: Add authentication system to secure the application",
        "PLANNING: Add testing infrastructure for the application",
        "PLANNING: Optimize the application performance",
        "PLANNING: Enhance the API functionality"
    ]

    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n--- Test {i}: {prompt[:50]}... ---")
        response = client.generate(prompt=prompt, system_instruction="You are a Principal AI Agent.")
        
        # Parse and display key aspects
        if "goal" in response:
            for line in response.split('\n'):
                if '"goal"' in line:
                    goal_text = line.split(':')[1].strip().strip('"').strip(',').strip('"')
                    print(f"Detected Goal: {goal_text}")
                    break
        if "tasks" in response:
            task_count = response.count('"id"')
            print(f"Tasks Generated: {task_count}")
        print(f"Response Length: {len(response)} characters")
        
        print(f"Response Length: {len(response)} characters")

    print("\n" + "=" * 80)
    print("GENERALIZATION TEST COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_generalization()
