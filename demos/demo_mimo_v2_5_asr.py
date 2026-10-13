#!/usr/bin/env python3
"""
MiMo-V2.5-ASR Demo - 语音识别模型
特点：支持中英双语、方言、歌词转写、复杂声学环境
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
        self.model_id = "mimo-v2.5-asr"
        self.base_url = MIMO_BASE_URL
        self.headers = get_headers()
    
    def print_header(self):
        print(f"\n{'='*60}")
        print(f"MiMo API Demo - MiMo-V2.5-ASR")
        print(f"{'='*60}")
        print(f"Model ID: {self.model_id}")
        print(f"Type: audio (Speech Recognition)")
        print(f"Description: 语音识别模型，支持中英双语、方言、歌词转写、复杂声学环境")
        print(f"Credit Ratio: 30M Credits/小时")
        print(f"{'='*60}\n")
    
    def run(self):
        self.print_header()
        
        print("语音识别功能说明")
        print("-" * 40)
        print("""
MiMo-V2.5-ASR 是小米的语音识别模型，支持多种语音转文字场景。

核心能力：
1. 中英双语识别：准确识别中文和英文语音
2. 方言识别：支持多种中国方言
3. 歌词转写：识别歌曲中的歌词内容
4. 复杂声学环境：在噪音环境下也能准确识别

使用方法：
- 需要提供音频输入（Base64编码或音频URL）
- 音频格式支持：wav, mp3, m4a等
- 按音频时长计费：30M Credits/小时

调用格式示例：
{
    "model": "mimo-v2.5-asr",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "input_audio",
                    "input_audio": {
                        "data": "data:audio/wav;base64,{音频Base64数据}"
                    }
                },
                {
                    "type": "text",
                    "text": "请识别这段音频的内容"
                }
            ]
        }
    ]
}

应用场景：
1. 智能客服：将客户语音转为文字，便于分析处理
2. 会议记录：自动转写会议内容，生成文字纪要
3. 字幕生成：为视频自动生成字幕
4. 语音笔记：将语音备忘录转为文字笔记
5. 方言保护：记录和转写方言语音资料

注意事项：
- 按音频时长计费，建议控制音频长度
- 音频质量影响识别准确率
- 支持实时流式识别
        """)


if __name__ == "__main__":
    demo = Demo()
    demo.run()