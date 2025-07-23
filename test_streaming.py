#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试逐条处理功能的脚本
"""

import json
import os
from main import SymbolEvolverPipeline

def create_test_data():
    """创建测试数据"""
    test_data = [
        {
            "id": "test_001",
            "img": "02973.png",
            "text": "This is a test meme"
        },
        {
            "id": "test_002", 
            "img": "13894.png",
            "text": "Another test meme"
        }
    ]
    
    # 确保测试数据目录存在
    os.makedirs("dataset/FHM", exist_ok=True)
    
    # 写入测试数据
    with open("dataset/FHM/test_streaming.jsonl", "w", encoding="utf-8") as f:
        for item in test_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    
    print("Test data created: dataset/FHM/test_streaming.jsonl")
    return "dataset/FHM/test_streaming.jsonl"

def test_streaming_pipeline():
    """测试逐条处理流水线"""
    print("=" * 60)
    print("Testing Streaming Pipeline")
    print("=" * 60)
    
    # 创建测试数据
    test_file = create_test_data()
    
    # 临时修改配置以使用测试文件
    from config import DatasetConfig
    
    class TestDatasetConfig(DatasetConfig):
        def _init_paths(self):
            """初始化数据集相关的路径"""
            base_dataset_dir = "dataset"
            base_output_dir = "output"
            self.input_path = f"./{base_dataset_dir}/{self.dataset_name}/test_streaming.jsonl"
            self.image_dir = f"./{base_dataset_dir}/{self.dataset_name}/images"
            
            # 定义各阶段的输出路径
            self.parsed_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_parsered.json"
            self.retrieved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_retrieved_results.json"
            self.translated_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_translator_output.json"
            self.planned_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_planner_output.json"
            self.solved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_solver_output.json"
    
    # 创建pipeline实例
    pipeline = SymbolEvolverPipeline("FHM")
    pipeline.dataset_config = TestDatasetConfig("FHM")
    
    # 运行逐条处理
    try:
        pipeline.run_streaming_pipeline()
        print("Streaming pipeline test completed successfully!")
    except Exception as e:
        print(f"Error during streaming pipeline test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_streaming_pipeline() 