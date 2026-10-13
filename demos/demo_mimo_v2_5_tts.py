#!/usr/bin/env python3
"""
MiMo-V2.5-TTS Demo - 高级语音合成模型
特点：内置多款高质量精品音色，支持精细化控制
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
        self.model_id = "mimo-v2.5-tts"
        self.base_url = MIMO_BASE_URL
        self.headers = get_headers()
    
    def print_header(self):
        print(f"\n{'='*60}")
        print(f"MiMo API Demo - MiMo-V2.5-TTS")
        print(f"{'='*60}")
        print(f"Model ID: {self.model_id}")
        print(f"Type: audio (Text-to-Speech)")
        print(f"Description: 高级语音合成模型，内置多款高质量精品音色，限时免费")
        print(f"{'='*60}\n")
    
    def run(self):
        self.print_header()
        
        # 示例1：使用预置音色进行语音合成
        print("示例1：使用预置音色进行语音合成")
        print("-" * 40)
        
        url = f"{self.base_url}/chat/completions"
        
        # TTS调用格式：目标文本放在assistant消息中，user消息用于风格控制
        payload = {
            "model": self.model_id,
            "messages": [
                {
                    "role": "user",
                    "content": "用温柔亲切的语调说话"
                },
                {
                    "role": "assistant",
                    "content": "你好！欢迎体验小米MiMo语音合成服务。今天天气真好，希望你有一个愉快的一天！"
                }
            ],
            "audio": {
                "format": "wav",
                "voice": "mimo_default"
            }
        }
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Sending TTS request...")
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
                    output_file = "output_tts_demo.wav"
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
        
        # 示例2：风格控制说明
        print("\n\n示例2：TTS风格控制方式")
        print("-" * 40)
        print("""
MiMo-V2.5-TTS 支持多种风格控制方式：

1. 自然语言控制（放在user消息中）：
   - "用轻快上扬的语调说话"
   - "用沉稳大气的纪录片旁白风格"
   - "模仿东北方言"

2. 标签控制（放在assistant消息文本开头）：
   - <style>Happy</style>明天是周五，好开心！
   - <style>Whisper</style>小声告诉你一个秘密...

3. 音频标签控制：
   - [笑声] 太有趣了！
   - [叹气] 唉，真没办法...
   - [咳嗽] 抱歉，嗓子不太舒服

可用预置音色：
   - mimo_default: MiMo默认音色
   - default_zh: 中文女声
   - default_en: 英文女声
        """)


if __name__ == "__main__":
    demo = Demo()
    demo.run()