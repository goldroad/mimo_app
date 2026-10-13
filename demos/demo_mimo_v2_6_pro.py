#!/usr/bin/env python3
"""
MiMo-V2.6-Pro Demo - 旗舰全模态模型
特点：1.02T总参数/42B激活参数，1M超长上下文，原生全模态感知（文本/图像/视频/音频）
Copyright: 八方网域-无涯
"""

import os
import sys

# Add demos directory and parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from base_demo import MiMoDemo

class Demo(MiMoDemo):
    def __init__(self):
        super().__init__("mimo-v2.6-pro")
    
    def run(self):
        self.print_header()
        
        # 示例1：复杂推理任务
        print("示例1：复杂推理任务")
        print("-" * 40)
        
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的AI助手，擅长处理复杂的推理和规划任务。请一步步思考问题。"
            },
            {
                "role": "user",
                "content": """我需要你帮我规划一个软件开发项目。项目要求：
                1. 开发一个Web应用，支持用户注册、登录、数据管理
                2. 使用Python Flask后端 + React前端
                3. 需要数据库支持（PostgreSQL）
                4. 部署到云服务器
                
                请提供详细的项目结构、技术选型理由、开发步骤和时间估算。"""
            }
        ]
        
        result = self.chat_completion(messages, max_tokens=1000, temperature=0.4)
        self.print_response(result)
        
        # 示例2：Agent任务演示
        print("\n\n示例2：Agent任务规划")
        print("-" * 40)
        
        messages = [
            {
                "role": "system",
                "content": """你是一个智能Agent，能够分解复杂任务并制定执行计划。
                你需要：
                1. 分析任务需求
                2. 识别关键步骤
                3. 评估每个步骤的可行性
                4. 生成详细的执行计划"""
            },
            {
                "role": "user",
                "content": "任务：分析当前AI大模型市场趋势，识别主要参与者，评估小米MiMo的竞争优势，并生成一份商业分析报告的大纲。"
            }
        ]
        
        result = self.chat_completion(messages, max_tokens=800, temperature=0.5)
        self.print_response(result)
        
        # 示例3：全模态理解
        print("\n\n示例3：全模态理解能力")
        print("-" * 40)
        
        messages = [
            {
                "role": "system",
                "content": "你是小米MiMo-V2.6-Pro全模态AI助手，能够理解图像、视频、音频和文本内容。"
            },
            {
                "role": "user",
                "content": "请详细介绍一下MiMo-V2.6-Pro的全模态感知能力，包括它支持哪些输入类型，以及如何处理跨模态信息。"
            }
        ]
        
        result = self.chat_completion(messages, max_tokens=600, temperature=0.5)
        self.print_response(result)


if __name__ == "__main__":
    demo = Demo()
    demo.run()
