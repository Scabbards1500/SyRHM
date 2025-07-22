#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SymbolEvolver Main Pipeline Controller

这是 SymbolEvolver 项目的主控脚本，按照以下顺序执行各个处理阶段：
1. Parser: 解析图片，提取元素和描述
2. Retrieval: 召回相似 meme (暂时跳过)
3. Translator: 翻译为符号逻辑表达式
4. Planner: 生成推理计划
5. Solver: 生成最终解决方案和标签
"""

import argparse
import sys
import os
from config import DatasetConfig
from pipeline import (ParserStage,
                      # RetrievalStage,
                      TranslatorStage,
                      PlannerStage,
                      SolverStage)


class SymbolEvolverPipeline:
    """SymbolEvolver 主控制器"""

    def __init__(self, dataset_name: str):
        self.dataset_config = DatasetConfig(dataset_name)
        self.parser = ParserStage()
        # self.retrieval = RetrievalStage()
        self.translator = TranslatorStage()
        self.planner = PlannerStage()
        self.solver = SolverStage()

    def run_pipeline(self, stages=None):
        """运行完整的处理流水线

        Args:
            stages: 要运行的阶段列表，如果为 None 则运行所有阶段
        """
        if stages is None:
            stages = ['parser', 'retrieval', 'translator', 'planner', 'solver']

        print("=" * 60)
        print(f"SymbolEvolver Pipeline Started")
        print(f"Dataset: {self.dataset_config.dataset_name}")
        print(f"Stages to run: {', '.join(stages)}")
        print("=" * 60)

        # 1. Parser 阶段
        if 'parser' in stages:
            print("🧩 Running Parser")
            self.parser.run(self.dataset_config)

        # # 2. Retrieval 阶段
        # if 'retrieval' in stages:
        #     print("🧩 Running retrieval")
        #     if not os.path.exists(self.dataset_config.parsed_output):
        #         print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
        #         print("Skipping retrieval stage. Please run parser first.")
        #     else:
        #         self.retrieval.run(self.dataset_config)

        # 3. Translator 阶段
        if 'translator' in stages:
            print("🧩 Running translator")
            if not os.path.exists(self.dataset_config.retrieved_output):
                print(f"Warning: Retrieved results file not found: {self.dataset_config.retrieved_output}")
                print("Skipping translator stage. Please run retrieval first.")
            else:
                self.translator.run(self.dataset_config)

        # 4. Planner 阶段
        if 'planner' in stages:
            print("🧩 Running planner")
            if not os.path.exists(self.dataset_config.translated_output):
                print(f"Warning: Translated results file not found: {self.dataset_config.translated_output}")
                print("Skipping planner stage. Please run translator first.")
            else:
                self.planner.run(self.dataset_config)

        # 5. Judgement 阶段
        if 'solver' in stages:
            print("🧩 Running solver")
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
            python main.py --dataset HarM --stages translator planner solver  # 运行指定阶段
        """
    )

    arg_parser.add_argument(
        '--dataset',
        choices=['FHM', 'HarM', 'MAMI'],
        help='要处理的数据集名称',
        default='FHM'
    )

    arg_parser.add_argument(
        '--stages',
        nargs='+',
        choices=['retrieval'],
        help='要运行的处理阶段 (默认运行除 retrieval 外的所有阶段)',
        # default=['parser','retrieval', 'translator', 'planner', 'solver'],
        # default=[ 'retrieval'],
        default=['planner', 'solver'],
    )

    args = arg_parser.parse_args()

    # 创建并运行pipeline
    pipeline = SymbolEvolverPipeline(args.dataset)
    pipeline.run_pipeline(args.stages)


if __name__ == "__main__":
    main()
