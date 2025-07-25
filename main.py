#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SymbolEvolver Main Pipeline Controller

这是 SymbolEvolver 项目的主控脚本，按照以下顺序执行各个处理阶段：
1. Parser: 解析图片，提取元素和描述
2. Insertion: 将解析后的训练数据插入向量数据库
3. Retrieval: 对测试数据进行召回
4. Translator: 翻译为符号逻辑表达式
5. Planner: 生成推理计划
6. Solver: 生成最终解决方案和标签
"""
import json

import argparse
import sys
import os
from config import DatasetConfig
from pipeline import (ParserStage,
                      # InsertionStage,
                      # RetrievalStage,
                      TranslatorStage,
                      PlannerStage,
                      SolverStage)


class SymbolEvolverPipeline:
    """SymbolEvolver 主控制器"""

    def __init__(self, dataset_name: str, mode: str):
        self.mode = mode
        self.dataset_config = DatasetConfig(dataset_name, mode)
        self.parser = ParserStage(use_openai=False)
        # self.insertion = InsertionStage()
        # self.retrieval = RetrievalStage()
        self.translator = TranslatorStage()
        self.planner = PlannerStage()
        self.solver = SolverStage()

    def create_empty_output_for_missing_stage(self, output_file, template_data, stage_name):
        """为缺失的中间阶段创建空输出文件"""
        print(f"Creating empty output for missing {stage_name} stage...")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)

        empty_output = []
        missing_ids = []

        for item in template_data:
            empty_item = {"id": item["id"]}

            if stage_name == "translator":
                # 为translator创建空结构
                empty_item.update({
                    "img": item.get("img", ""),
                    "elements": item.get("elements", []),
                    "description": item.get("description", ""),
                    "symbolic_description": {
                        "symbol_definition": ["ERROR: Missing translator output"],
                        "symbolic_logic": []
                    },
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": "ERROR: Missing translator output"
                })
                missing_ids.append({
                    "id": item["id"],
                    "missing_stage": "translator",
                    "img": item.get("img", ""),
                    "description": item.get("description", "")
                })
            elif stage_name == "planner":
                # 为planner创建空结构
                empty_item.update({
                    "img": item.get("img", ""),
                    "symbolic_description": item.get("symbolic_description", {}),
                    "symbolic_plan": [],
                    "elements": item.get("elements", []),
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": item.get("symbolic_context", "")
                })
                missing_ids.append({
                    "id": item["id"],
                    "missing_stage": "planner",
                    "img": item.get("img", ""),
                    "description": item.get("description", "")
                })
            elif stage_name == "solver":
                # 为solver创建空结构
                empty_item.update({
                    "img": item.get("img", ""),
                    "symbolic_description": item.get("symbolic_description", {}),
                    "symbolic_plan": item.get("symbolic_plan", []),
                    "symbolic_solution": [],
                    "label": 0,
                    "confidence": 0.0,
                    "reasoning": "ERROR: Missing solver output"
                })
                missing_ids.append({
                    "id": item["id"],
                    "missing_stage": "solver",
                    "img": item.get("img", ""),
                    "description": item.get("description", "")
                })

            empty_output.append(empty_item)

        # 保存空输出文件
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(empty_output, f, indent=2, ensure_ascii=False)

        # 保存缺失的ID到单独文件
        missing_file = os.path.join(os.path.dirname(output_file),
                                    f"{self.dataset_config.dataset_name}_missing_items.json")
        if os.path.exists(missing_file):
            with open(missing_file, "r", encoding="utf-8") as f:
                existing_missing = json.load(f)
        else:
            existing_missing = []

        # 合并并去重
        all_missing = existing_missing + missing_ids
        unique_missing = []
        seen_ids = set()
        for item in all_missing:
            if item["id"] not in seen_ids:
                unique_missing.append(item)
                seen_ids.add(item["id"])

        with open(missing_file, "w", encoding="utf-8") as f:
            json.dump(unique_missing, f, indent=2, ensure_ascii=False)

        print(f"Created empty {stage_name} output with {len(empty_output)} items")
        print(f"Saved {len(missing_ids)} missing items to {missing_file}")

        return missing_ids

    def run_pipeline(self, stages=None, target_ids=None):
        """运行完整的处理流水线

        Args:
            stages: 要运行的阶段列表，如果为 None 则运行所有阶段
            target_ids: 要处理的特定ID列表，如果为 None 则处理所有数据
        """
        if stages is None:
            stages = ['parser', 'insertion', 'retrieval', 'translator', 'planner', 'solver']

        print("=" * 60)
        print(f"SymbolEvolver Pipeline Started")
        print(f"Dataset: {self.dataset_config.dataset_name}")
        print(f"Stages to run: {', '.join(stages)}")
        if target_ids:
            print(f"Target IDs: {target_ids}")
        print("=" * 60)

        # 1. Parser 阶段
        if 'parser' in stages:
            self.parser.run(self.dataset_config)

        # 2. Insertion 阶段
        if 'insertion' in stages:
            print("🆗insertion")
            if not os.path.exists(self.dataset_config.parsed_output):
                print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
                print("Skipping insertion stage. Please run parser first.")
            else:
                self.insertion.run(self.dataset_config)

        # 3. Retrieval 阶段
        if 'retrieval' in stages:
            if not os.path.exists(self.dataset_config.parsed_output):
                print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
                print("Skipping retrieval stage. Please run parser first.")
            else:
                self.retrieval.run(self.dataset_config)

        # 4. Translator 阶段
        if 'translator' in stages:
            if not os.path.exists(self.dataset_config.retrieved_output):
                print(f"Warning: Retrieved results file not found: {self.dataset_config.retrieved_output}")
                print("Skipping translator stage. Please run retrieval first.")
            else:
                self.translator.run(self.dataset_config, target_ids)
                # 如果只运行到translator，为后续阶段创建占位符
                if 'planner' not in stages and 'solver' not in stages:
                    print("Creating placeholder outputs for planner and solver stages...")
                    # 读取translated数据作为模板
                    with open(self.dataset_config.translated_output, "r", encoding="utf-8") as f:
                        template_data = json.load(f)
                    self.create_empty_output_for_missing_stage(
                        self.dataset_config.planned_output,
                        template_data,
                        "planner"
                    )
                    self.create_empty_output_for_missing_stage(
                        self.dataset_config.solved_output,
                        template_data,
                        "solver"
                    )

        # 5. Planner 阶段
        if 'planner' in stages:
            if not os.path.exists(self.dataset_config.translated_output):
                print(f"Warning: Translated results file not found: {self.dataset_config.translated_output}")
                print("Skipping planner stage. Please run translator first.")
            else:
                self.planner.run(self.dataset_config, target_ids)
                # 如果只运行到planner，为solver创建占位符
                if 'solver' not in stages:
                    print("Creating placeholder output for solver stage...")
                    # 读取planned数据作为模板
                    with open(self.dataset_config.planned_output, "r", encoding="utf-8") as f:
                        template_data = json.load(f)
                    self.create_empty_output_for_missing_stage(
                        self.dataset_config.solved_output,
                        template_data,
                        "solver"
                    )

        # 6. Solver 阶段
        if 'solver' in stages:
            if not os.path.exists(self.dataset_config.planned_output):
                print(f"Warning: Planned results file not found: {self.dataset_config.planned_output}")
                print("Skipping solver stage. Please run planner first.")
            else:
                self.solver.run(self.dataset_config, target_ids)

        print("=" * 60)
        print("SymbolEvolver Pipeline Completed Successfully!")
        print("=" * 60)


def main():
    """主函数，处理命令行参数并启动流水线"""

    # 创建了一个命令行参数解析器（parser）
    arg_parser = argparse.ArgumentParser(
        description="SymbolEvolver Pipeline - Automated meme analysis through symbolic reasoning",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Examples:
            python main.py --dataset MAMI                           # 运行完整流水线
            python main.py --dataset FHM --stages parser           # 只运行解析阶段
            python main.py --dataset HarM --stages insertion retrieval  # 运行指定阶段
        """
    )

    arg_parser.add_argument(
        '--dataset',
        choices=['FHM', 'HarM', 'MAMI'],
        help='要处理的数据集名称',
        default='FHM'
    )

    arg_parser.add_argument(
        '--mode',
        choices=['train', 'test'],
        help='是train 的输入形式还是test的测试形式',
        default='train'
    )

    arg_parser.add_argument(
        '--stages',
        nargs='+',
        choices=['parser', 'insertion', 'retrieval', 'translator', 'planner', 'solver'],
        help='要运行的处理阶段 (默认运行除 retrieval 外的所有阶段)',
        default=['parser'],
        # default=['parser', 'insertion'],  #train
        # default=['parser', 'retrieval', 'translator', 'planner', 'solver'], #test
    )

    args = arg_parser.parse_args()

    # 创建并运行pipeline
    pipeline = SymbolEvolverPipeline(args.dataset, args.mode)
    pipeline.run_pipeline(args.stages)


if __name__ == "__main__":
    main()
