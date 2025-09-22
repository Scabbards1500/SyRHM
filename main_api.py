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
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
from config import DatasetConfig
from pipeline import (ParserStage,
                      InsertionStage,
                      RetrievalStage,
                      ExtractorStage,
                      TranslatorStage,
                      PlannerStage,
                      SolverStage
                      )
from utils.modle_caller import LocalLLMModelCaller, LocalVLMModelCaller, LocalLLMModelCaller_VLLM
import multiprocessing as mp


class SymbolEvolverPipeline:
    """SymbolEvolver 主控制器"""
    def __init__(self, dataset_name: str, mode: str, use_api_model: bool = True, api_model_vlm: str = "qwen",
                 api_model_llm:str="qwen",
                 use_local_model: bool = False, use_vllm = False):
        self.mode = mode
        self.dataset_config = DatasetConfig(dataset_name, mode)
        self.use_local_model = use_local_model
        self.use_api_model = use_api_model
        self.api_model_vlm = api_model_vlm
        self.api_model_llm = api_model_llm

        # ✅ 只在 use_local_model=True 且 use_vllm=False 时加载两个模型
        # ✅ 我们的硬件只支持加载一个模型（比如只加载 local_vlm_model）
        self.local_vlm_model = None
        self.local_llm_model = None

        if use_local_model:
            # self.local_vlm_model = LocalVLMModelCaller()
            if use_vllm:
                print("vllm")
                # self.local_llm_model = LocalLLMModelCaller_VLLM()
            else:
                print("transformer")
                # self.local_llm_model = LocalLLMModelCaller()


        self.parser = ParserStage(use_api_model=use_api_model,
                                  api_model=api_model_vlm,
                                  use_local_model=use_local_model,
                                  local_vlm_model=self.local_vlm_model)
        self.insertion = InsertionStage()
        self.retrieval = RetrievalStage()
        self.extractor = ExtractorStage(use_api_model=use_api_model,
                                        api_model=api_model_vlm,
                                        use_vlm=False, use_llm=False,
                                        use_local_model=use_local_model,
                                        local_vlm_model=self.local_vlm_model,
                                        local_llm_model=self.local_llm_model)
        self.translator = TranslatorStage(use_api_model=use_api_model,
                                          api_model=api_model_llm,
                                          use_local_model=use_local_model,
                                          local_llm_model=self.local_llm_model)
        self.planner = PlannerStage(use_api_model=use_api_model,
                                    api_model=api_model_llm,
                                    use_local_model=use_local_model,
                                    local_llm_model=self.local_llm_model)
        self.solver = SolverStage(use_api_model=use_api_model,
                                  api_model=api_model_vlm,
                                  use_vlm=True,
                                  use_local_model=use_local_model,
                                  local_vlm_model=self.local_vlm_model,
                                  local_llm_model=self.local_llm_model)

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

        # 2. Insertion 阶段
        if 'insertion' in stages:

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
            python main.py --dataset FHM                           # 运行完整流水线
            python main.py --dataset FHM --stages parser           # 只运行解析阶段
            python main.py --dataset FHM --stages insertion retrieval  # 运行指定阶段
            """
    )

    arg_parser.add_argument(
        '--dataset',
        choices=['FHM', 'HarM', 'HarM-P','MultiOff'],
        help='要处理的数据集名称',
        default='HarM'
    )

    arg_parser.add_argument(
        '--mode',
        choices=['train', 'test'],
        help='是train 的输入形式还是test的测试形式',
        default='train'
    )

    arg_parser.add_argument(
        '--api_model_vlm',
        choices=['openai', 'qwen', 'claude','intern'],
        default='intern',
        help='为API任务选择模型类型 (openai, qwen, claude,intern)'
    )
    arg_parser.add_argument(
        '--api_model_llm',
        choices=['openai', 'qwen'],
        default='qwen',
        help='为API任务选择模型类型 (openai, qwen, claude,intern)'
    )
    arg_parser.add_argument(
        '--use_api_model',
        action='store_true',
        default=True, # 默认不使用API模型，除非明确指定
        help='是否使用API模型 (VL 和 LLM 任务)'
    )


    arg_parser.add_argument(
        '--use_local_model',
        action='store_true',
        default=False,
        help='使用本地模型进行推理'
    )

    arg_parser.add_argument(
        '--stages',
        nargs='+',
        choices=['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver'],
        help='要运行的处理阶段 (默认运行除 retrieval 外的所有阶段)',
        # default=['parser'],
        # default=['insertion']
        # default=['insertion','retrieval','extractor','translator'],
        # default=['extractor'],
        # default=['extractor','translator'],
        # default=['translator','planner'],
        default=['solver']
        # default=['planner']
        # default=['translator']
    )

    args = arg_parser.parse_args()

    # 创建并运行pipeline
    pipeline = SymbolEvolverPipeline(
        dataset_name=args.dataset,
        mode=args.mode,
        use_api_model=args.use_api_model, # 直接使用 --use_api_model 标志
        api_model_vlm=args.api_model_vlm,
        api_model_llm=args.api_model_llm,
        use_local_model=args.use_local_model,
        # use_vllm 参数没有在 argparse 中定义，使用 SymbolEvolverPipeline 的默认值
    )
    pipeline.run_pipeline(args.stages)


if __name__ == "__main__":
    # mp.set_start_method("spawn", force=True)
    main()
