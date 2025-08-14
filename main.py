#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SymbolEvolver Main Pipeline Controller

这是 SymbolEvolver 项目的主控脚本，按照以下顺序执行各个处理阶段：
1. Parser: 解析图片，提取元素和描述
2. Insertion: 将解析后的训练数据插入向量数据库
3. Retrieval: 对测试数据进行召回
4. Extractor: 提取 Premise 和 Statement
5. Translator: 翻译为符号逻辑表达式
6. Planner: 生成推理计划
7. Solver: 生成最终解决方案和标签
"""
import json

import argparse
import sys
import os
from config import DatasetConfig
from pipeline import (ParserStage,
                      # InsertionStage,
                      # RetrievalStage,
                      ExtractorStage,
                      TranslatorStage,
                      PlannerStage,
                      SolverStage)


class SymbolEvolverPipeline:
    """SymbolEvolver 主控制器"""

    def __init__(self, dataset_name: str, mode: str, use_openai_vl: bool = False, use_openai_llm: bool = True):
        self.mode = mode
        self.dataset_config = DatasetConfig(dataset_name, mode)
        self.parser = ParserStage(use_openai=use_openai_vl)
        # self.insertion = InsertionStage()
        # self.retrieval = RetrievalStage()
        self.extractor = ExtractorStage(use_openai=True,use_vlm=True,use_llm=False)
        self.translator = TranslatorStage(use_openai=True)
        self.planner = PlannerStage(use_openai=True)
        self.solver = SolverStage(use_openai=True,use_vlm=True)

    def run_pipeline(self, stages=None):
        """运行完整的处理流水线

        Args:
            stages: 要运行的阶段列表，如果为 None 则运行所有阶段
            target_ids: 要处理的特定ID列表，如果为 None 则处理所有数据
        """
        if stages is None:
            stages = ['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver']

        print("=" * 60)
        print(f"SymbolEvolver Pipeline Started")
        print(f"Dataset: {self.dataset_config.dataset_name}")
        print(f"Stages to run: {', '.join(stages)}")
        print("=" * 60)

        # 1. Parser 阶段
        if 'parser' in stages:
            self.parser.run(self.dataset_config)

        # # 2. Insertion 阶段
        # if 'insertion' in stages:

        #     if not os.path.exists(self.dataset_config.parsed_output):
        #         print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
        #         print("Skipping insertion stage. Please run parser first.")
        #     else:
        #         self.insertion.run(self.dataset_config)
        #
        # # 3. Retrieval 阶段
        # if 'retrieval' in stages:
        #     if not os.path.exists(self.dataset_config.parsed_output):
        #         print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
        #         print("Skipping retrieval stage. Please run parser first.")
        #     else:
        #         self.retrieval.run(self.dataset_config)

        # 4. Extractor 阶段
        if 'extractor' in stages:
            if not os.path.exists(self.dataset_config.retrieved_output):
                print(f"Warning: Retrieved results file not found: {self.dataset_config.retrieved_output}")
                print("Skipping extractor stage. Please run retrieval first.")
            else:
                self.extractor.run(self.dataset_config)

        # 5. Translator 阶段
        if 'translator' in stages:
            if not os.path.exists(self.dataset_config.extracted_output):
                print(f"Warning: Extracted results file not found: {self.dataset_config.extracted_output}")
                print("Skipping translator stage. Please run extractor first.")
            else:
                self.translator.run(self.dataset_config)

        # 6. Planner 阶段
        if 'planner' in stages:
            if not os.path.exists(self.dataset_config.translated_output):
                print(f"Warning: Translated results file not found: {self.dataset_config.translated_output}")
                print("Skipping planner stage. Please run translator first.")
            else:
                self.planner.run(self.dataset_config)

        # 7. Solver 阶段
        if 'solver' in stages:
            if not os.path.exists(self.dataset_config.planned_output):
                print(f"Warning: Planned results file not found: {self.dataset_config.planned_output}")
                print("Skipping solver stage. Please run planner first.")
            else:
                self.solver.run(self.dataset_config)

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
        default='MAMI'
    )

    arg_parser.add_argument(
        '--mode',
        choices=['train', 'test'],
        help='是train 的输入形式还是test的测试形式',
        default='train'
    )

    arg_parser.add_argument(
        '--use_openai_vl',
        action='store_true',
        help='为VL任务使用OpenAI模型'
    )

    arg_parser.add_argument(
        '--use_openai_llm',
        action='store_true',
        help='为LLM任务使用OpenAI模型'
    )

    arg_parser.add_argument(
        '--stages',
        nargs='+',
        choices=['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver'],
        help='要运行的处理阶段 (默认运行除 retrieval 外的所有阶段)',
        default=['extractor', 'translator', 'planner', 'solver'],
        # default=['parser', 'insertion'],  #train
        # default=['parser', 'retrieval', 'extractor', 'translator', 'planner', 'solver'], #test
    )

    args = arg_parser.parse_args()

    # 创建并运行pipeline
    pipeline = SymbolEvolverPipeline(args.dataset, args.mode, args.use_openai_vl, args.use_openai_llm)
    pipeline.run_pipeline(args.stages)


if __name__ == "__main__":
    main()