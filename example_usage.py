#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SymbolEvolver 逐条处理模式使用示例
"""

import json
import os
from main import SymbolEvolverPipeline

def example_streaming_processing():
    """示例：逐条处理模式"""
    print("=" * 60)
    print("SymbolEvolver 逐条处理模式示例")
    print("=" * 60)
    
    # 1. 创建示例数据
    create_sample_data()
    
    # 2. 运行逐条处理
    run_streaming_pipeline()
    
    # 3. 查看结果
    show_results()

def create_sample_data():
    """创建示例数据"""
    print("\n1. 创建示例数据...")
    
    # 确保目录存在
    os.makedirs("dataset/FHM", exist_ok=True)
    os.makedirs("dataset/FHM/images", exist_ok=True)
    
    # 示例数据
    sample_data = [
        {
            "id": "sample_001",
            "img": "02973.png",
            "text": "This is a sample meme for testing"
        },
        {
            "id": "sample_002",
            "img": "13894.png", 
            "text": "Another sample meme for demonstration"
        },
        {
            "id": "sample_003",
            "img": "16952.png",
            "text": "Third sample meme to show the pipeline"
        }
    ]
    
    # 写入JSONL文件
    with open("dataset/FHM/sample_data.jsonl", "w", encoding="utf-8") as f:
        for item in sample_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    
    print("✓ 示例数据已创建: dataset/FHM/sample_data.jsonl")

def run_streaming_pipeline():
    """运行逐条处理流水线"""
    print("\n2. 运行逐条处理流水线...")
    
    # 创建自定义配置
    from config import DatasetConfig
    
    class SampleDatasetConfig(DatasetConfig):
        def _init_paths(self):
            """使用示例数据文件"""
            base_dataset_dir = "dataset"
            base_output_dir = "output"
            self.input_path = f"./{base_dataset_dir}/{self.dataset_name}/sample_data.jsonl"
            self.image_dir = f"./{base_dataset_dir}/{self.dataset_name}/images"
            
            # 定义各阶段的输出路径
            self.parsed_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_parsered.json"
            self.retrieved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_retrieved_results.json"
            self.translated_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_translator_output.json"
            self.planned_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_planner_output.json"
            self.solved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_solver_output.json"
    
    # 创建pipeline实例
    pipeline = SymbolEvolverPipeline("FHM")
    pipeline.dataset_config = SampleDatasetConfig("FHM")
    
    # 运行逐条处理
    try:
        pipeline.run_streaming_pipeline()
        print("✓ 逐条处理流水线运行完成")
    except Exception as e:
        print(f"✗ 处理过程中出现错误: {e}")
        print("注意：这可能是正常的，因为示例图片文件可能不存在")

def show_results():
    """显示处理结果"""
    print("\n3. 查看处理结果...")
    
    output_file = "output/FHM/FHM_solver_output.json"
    
    if os.path.exists(output_file):
        with open(output_file, "r", encoding="utf-8") as f:
            results = json.load(f)
        
        print(f"✓ 处理完成，共处理 {len(results)} 条数据")
        print(f"✓ 结果保存在: {output_file}")
        
        # 显示第一条结果的结构
        if results:
            print("\n第一条数据的结构:")
            first_item = results[0]
            for key, value in first_item.items():
                if isinstance(value, dict):
                    print(f"  {key}: {{...}}")
                elif isinstance(value, list):
                    print(f"  {key}: [{len(value)} items]")
                else:
                    print(f"  {key}: {value}")
    else:
        print("✗ 输出文件不存在，可能是处理过程中出现错误")

def example_batch_processing():
    """示例：批量处理模式"""
    print("\n" + "=" * 60)
    print("SymbolEvolver 批量处理模式示例")
    print("=" * 60)
    
    print("\n批量处理模式使用方法:")
    print("python main.py --dataset FHM --mode batch --stages parser")
    print("python main.py --dataset FHM --mode batch --stages translator planner solver")
    
    print("\n批量处理模式特点:")
    print("- 将整个数据集加载到内存中")
    print("- 按阶段批量处理")
    print("- 每个阶段完成后保存中间结果")
    print("- 适合小数据集或需要中间结果的场景")

def main():
    """主函数"""
    print("SymbolEvolver 处理模式示例")
    print("请选择要演示的模式:")
    print("1. 逐条处理模式")
    print("2. 批量处理模式说明")
    print("3. 退出")
    
    choice = input("\n请输入选择 (1-3): ").strip()
    
    if choice == "1":
        example_streaming_processing()
    elif choice == "2":
        example_batch_processing()
    elif choice == "3":
        print("退出示例程序")
    else:
        print("无效选择，默认运行逐条处理模式示例")
        example_streaming_processing()

if __name__ == "__main__":
    main() 