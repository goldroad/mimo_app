#!/usr/bin/env python3
"""
MiMo-V2.5-TTS-VoiceDesign Demo - 音色设计模型
特点：通过一句话快速定义并生成全新音色
Copyright: 八方网域-无涯
"""

import os
import sys
import base64

# Add demos directory and parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from config import MIMO_BASE_URL, MIMO_API_KEY, get_headers
import requests
from datetime import datetime

class Demo:
    def __init__(self):
        self.model_id = "mimo-v2.5-tts-voicedesign"
        self.base_url = MIMO_BASE_URL
        self.headers = get_headers()
    
    def print_header(self):
        print(f"\n{'='*60}")
        print(f"MiMo API Demo - MiMo-V2.5-TTS-VoiceDesign")
        print(f"{'='*60}")
        print(f"Model ID: {self.model_id}")
        print(f"Type: audio (Voice Design)")
        print(f"Description: 音色设计模型，通过一句话快速定义并生成全新音色，限时免费")
        print(f"{'='*60}\n")
    
    def run(self):
        self.print_header()
        
        # 示例：通过文本描述生成新音色
        print("示例：通过文本描述设计音色")
        print("-" * 40)
        
        url = f"{self.base_url}/chat/completions"
        
        # VoiceDesign调用格式：user消息描述音色特征，assistant消息是合成文本
        payload = {
            "model": self.model_id,
            "messages": [
                {
                    "role": "user",
                    "content": "温柔知性的女性声音，语速适中，带有亲切感"
                },
                {
                    "role": "assistant",
                    "content": "您好，欢迎来到小米智能客服中心。我是您的专属助手，很高兴为您服务。请问有什么可以帮助您的吗？"
                }
            ],
            "audio": {
                "format": "wav"
            }
        }
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Sending VoiceDesign request...")
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Request successful!")
                
                # Extract audio data
                message = result.get("choices", [{}])[0].get("message", {})
                audio_data = message.get("audio", {}).get("data", "")
                
                if audio_data:
                    audio_bytes = base64.b64decode(audio_data)
                    output_file = "output_voicedesign_demo.wav"
                    with open(output_file, "wb") as f:
                        f.write(audio_bytes)
                    print(f"Audio saved to: {output_file}")
                    print(f"Audio size: {len(audio_bytes)} bytes")
                else:
                    print("No audio data in response")
                    print(f"Response: {result}")
            else:
                print(f"Error {response.status_code}: {response.text[:300]}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # 音色描述示例
        print("\n\n音色描述示例：")
        print("-" * 40)
        print("""
1. 温柔知性的女性新闻主播
   "温柔知性的女性声音，语调专业权威，语速适中"

2. 活泼可爱的儿童故事讲述者
   "活泼可爱的童声，语调生动有趣，充满想象力"

3. 沉稳大气的纪录片旁白
   "沉稳大气的男声，语调深沉有力，适合纪录片解说"

4. 充满未来感的AI助手
   "清脆悦耳的电子音，带有轻微的科技感，语调友好"

5. 东北方言大姐
   "热情豪爽的东北女声，带有明显的东北口音"
        """)


if __name__ == "__main__":
    demo = Demo()
    demo.run()