#!/usr/bin/env python3
"""
MiMo API configuration and utility functions.
Copyright: 八方网域-无涯
"""

import os
from dotenv import load_dotenv

# Load environment variables (override existing env vars from .env file)
load_dotenv(override=True)

# API Configuration
MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")
MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")

# Model definitions with descriptions (V2.6 text/multimodal + V2.5 audio series)
MODELS = {
    "mimo-v2.6-pro": {
        "name": "MiMo-V2.6-Pro",
        "type": "multimodal",
        "description": "旗舰推理模型，1.02T总参数/42B激活参数，1M超长上下文，原生全模态感知（文本/图像/视频/音频），适合长程Agent任务",
        "features": ["极致Agent性能", "全模态感知", "长程任务规划", "自主纠错", "1M上下文"],
        "context_length": "1M tokens",
        "credit_ratio": "无上下文阶梯系数"
    },
    "mimo-v2.5-asr": {
        "name": "MiMo-V2.5-ASR",
        "type": "audio",
        "description": "语音识别模型，支持中英双语、方言、歌词转写、复杂声学环境，准确率行业领先",
        "features": ["中英双语", "方言识别", "歌词转写", "噪声鲁棒"],
        "context_length": "N/A",
        "credit_ratio": "30M/h"
    },
    "mimo-v2.5-tts": {
        "name": "MiMo-V2.5-TTS",
        "type": "audio",
        "description": "高级语音合成模型，内置多款高质量精品音色，支持精细化控制，限时免费",
        "features": ["精品音色", "风格指令理解", "语速情绪控制"],
        "context_length": "N/A",
        "credit_ratio": "免费"
    },
    "mimo-v2.5-tts-voiceclone": {
        "name": "MiMo-V2.5-TTS-VoiceClone",
        "type": "audio",
        "description": "音色克隆模型，基于少量音频样本即可高保真复刻目标音色，限时免费",
        "features": ["音色克隆", "高保真复刻", "泛化稳定性"],
        "context_length": "N/A",
        "credit_ratio": "免费"
    },
    "mimo-v2.5-tts-voicedesign": {
        "name": "MiMo-V2.5-TTS-VoiceDesign",
        "type": "audio",
        "description": "音色设计模型，通过一句话快速定义并生成全新音色，限时免费",
        "features": ["音色设计", "文本描述生成", "快速创建"],
        "context_length": "N/A",
        "credit_ratio": "免费"
    }
}

def get_headers():
    """Get API request headers"""
    return {
        "api-key": MIMO_API_KEY,
        "Content-Type": "application/json"
    }

def get_model_info(model_id):
    """Get model information by ID"""
    return MODELS.get(model_id, None)

def fetch_models():
    """Fetch current model IDs from official GET /v1/models; returns None on failure."""
    import requests

    try:
        response = requests.get(
            f"{MIMO_BASE_URL}/models",
            headers={"api-key": MIMO_API_KEY},
            timeout=15,
        )
        response.raise_for_status()
        ids = [
            item.get("id")
            for item in response.json().get("data", [])
            if isinstance(item, dict) and item.get("id")
        ]
        return ids or None
    except Exception as e:
        print(f"[MiMo] 拉取官方模型列表失败：{e}")
        return None

def list_models():
    """List all available models (official /v1/models first, fallback to local config)"""
    official = fetch_models() if MIMO_API_KEY else None
    if official:
        print("\nMiMo Official Available Models (GET /v1/models)")
        print("=" * 60)
        for model_id in official:
            info = MODELS.get(model_id)
            print(f"\nModel ID: {model_id}")
            if info:
                print(f"Name: {info['name']}")
                print(f"Type: {info['type']}")
                print(f"Description: {info['description']}")
                print(f"Features: {', '.join(info['features'])}")
                print(f"Context Length: {info['context_length']}")
                print(f"Credit Ratio: {info['credit_ratio']}")
            else:
                print("Name: 官方新模型（本地暂无说明）")
            print("-" * 40)
        return

    print("\nMiMo Available Models (本地内置配置，未同步官方 /v1/models)")
    print("=" * 60)
    for model_id, info in MODELS.items():
        print(f"\nModel ID: {model_id}")
        print(f"Name: {info['name']}")
        print(f"Type: {info['type']}")
        print(f"Description: {info['description']}")
        print(f"Features: {', '.join(info['features'])}")
        print(f"Context Length: {info['context_length']}")
        print(f"Credit Ratio: {info['credit_ratio']}")
        print("-" * 40)

if __name__ == "__main__":
    print("MiMo API Configuration:")
    print(f"Base URL: {MIMO_BASE_URL}")
    print(f"API Key: {MIMO_API_KEY[:10]}..." if MIMO_API_KEY else "API Key: Not set")
    print(f"API Key Format: {'tp- (Token Plan)' if MIMO_API_KEY.startswith('tp-') else 'sk- (Pay-as-you-go)' if MIMO_API_KEY.startswith('sk-') else 'Unknown'}")
    list_models()