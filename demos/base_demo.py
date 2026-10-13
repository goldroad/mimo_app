#!/usr/bin/env python3
"""
Base demo template for MiMo API models (V2.6 text/multimodal + V2.5 audio).
Copyright: 八方网域-无涯
"""

import os
import sys
import json
import requests
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MIMO_BASE_URL, MIMO_API_KEY, get_headers, get_model_info

class MiMoDemo:
    """Base class for MiMo model demos"""
    
    def __init__(self, model_id):
        self.model_id = model_id
        self.model_info = get_model_info(model_id)
        self.base_url = MIMO_BASE_URL
        self.headers = get_headers()
        
    def print_header(self):
        """Print demo header"""
        print(f"\n{'='*60}")
        print(f"MiMo API Demo - {self.model_info['name']}")
        print(f"{'='*60}")
        print(f"Model ID: {self.model_id}")
        print(f"Type: {self.model_info['type']}")
        print(f"Description: {self.model_info['description']}")
        print(f"Features: {', '.join(self.model_info['features'])}")
        print(f"Credit Ratio: {self.model_info['credit_ratio']}")
        print(f"{'='*60}\n")
    
    def chat_completion(self, messages, max_tokens=1024, temperature=0.7, **kwargs):
        """Send chat completion request"""
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            **kwargs
        }
        
        try:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Sending request to {self.model_id}...")
            response = requests.post(url, headers=self.headers, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Request successful!")
                return result
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Error {response.status_code}: {response.text[:300]}")
                return None
                
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Exception: {e}")
            return None
    
    def print_response(self, result):
        """Print response in formatted way"""
        if result and "choices" in result:
            for choice in result["choices"]:
                message = choice.get("message", {})
                content = message.get("content", "")
                reasoning = message.get("reasoning_content", "")
                
                if reasoning:
                    print(f"\nReasoning Process:")
                    print(reasoning[:500] + "..." if len(reasoning) > 500 else reasoning)
                
                print(f"\nResponse:")
                print(content)
                
                # Print usage if available
                usage = result.get("usage", {})
                if usage:
                    print(f"\nToken Usage:")
                    print(f"  Prompt tokens: {usage.get('prompt_tokens', 'N/A')}")
                    print(f"  Completion tokens: {usage.get('completion_tokens', 'N/A')}")
                    print(f"  Total tokens: {usage.get('total_tokens', 'N/A')}")
                    
                    # Print detailed token info if available
                    details = usage.get('completion_tokens_details', {})
                    if details:
                        reasoning_tokens = details.get('reasoning_tokens', 0)
                        if reasoning_tokens:
                            print(f"  Reasoning tokens: {reasoning_tokens}")
    
    def run(self):
        """Run the demo - to be implemented by subclasses"""
        raise NotImplementedError("Subclass must implement run() method")


if __name__ == "__main__":
    # List available demos
    print("Available MiMo Model Demos:")
    print("-" * 40)
    for model_id in [
        "mimo-v2.6-pro",
        "mimo-v2.5-asr",
        "mimo-v2.5-tts",
        "mimo-v2.5-tts-voiceclone",
        "mimo-v2.5-tts-voicedesign"
    ]:
        info = get_model_info(model_id)
        print(f"{model_id}: {info['name']}")
    
    print("\nUsage: python demos/base_demo.py")