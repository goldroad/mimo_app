#!/usr/bin/env python3
"""
MiMo-V2.5-TTS-VoiceClone Demo - 音色克隆模型
特点：基于少量音频样本即可高保真复刻目标音色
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
        self.model_id = "mimo-v2.5-tts-voiceclone"
        self.base_url = MIMO_BASE_URL
        self.headers = get_headers()
    
    def print_header(self):
        print(f"\n{'='*60}")
        print(f"MiMo API Demo - MiMo-V2.5-TTS-VoiceClone")
        print(f"{'='*60}")
        print(f"Model ID: {self.model_id}")
        print(f"Type: audio (Voice Clone)")
        print(f"Description: 音色克隆模型，基于少量音频样本即可高保真复刻目标音色，限时免费")
        print(f"{'='*60}\n")
    
    def run(self):
        self.print_header()
        
        print("音色克隆功能说明")
        print("-" * 40)
        print("""
MiMo-V2.5-TTS-VoiceClone 支持通过音频样本克隆任意音色。

使用方法：
1. 准备目标音色的音频样本（Base64编码）
2. 在audio.voice参数中传入音频数据
3. 在assistant消息中放入要合成的文本

调用格式示例：
{
    "model": "mimo-v2.5-tts-voiceclone",
    "messages": [
        {"role": "user", "content": ""},
        {"role": "assistant", "content": "要合成的文本内容"}
    ],
    "audio": {
        "format": "wav",
        "voice": "data:audio/mpeg;base64,{音频Base64数据}"
    }
}

注意事项：
- 音频样本建议3-10秒，清晰无噪音
- 支持wav、mp3等常见格式
- 克隆效果取决于音频样本质量
- 限时免费，不消耗Token Plan额度
        """)


if __name__ == "__main__":
    demo = Demo()
    demo.run()