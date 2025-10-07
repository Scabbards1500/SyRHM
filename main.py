#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MemOracle Main Pipeline Controller

This is the main control script for the MemOracle project, executing processing stages in the following order:
1. Parser: Parse images and extract elements and descriptions
2. Insertion: Insert parsed training data into vector database
3. Retrieval: Retrieve similar samples for test data
4. Extractor: Extract Premise and Statement
5. Translator: Translate to symbolic logic expressions
6. Planner: Generate reasoning plans
7. Solver: Generate final solutions and labels
"""
import json

import argparse
import sys
import os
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


class MemOraclePipeline:
    """MemOracle Main Controller"""
    def __init__(self, dataset_name: str, mode: str, use_api_model: bool = True, api_model: str = "openai",
                 use_local_model: bool = False, use_vllm = True):
        self.mode = mode
        self.dataset_config = DatasetConfig(dataset_name, mode)
        self.use_local_model = use_local_model
        self.use_api_model = use_api_model
        self.api_model = api_model

        # ✅ Only load two models when use_local_model=True and use_vllm=False
        # ✅ Our hardware only supports loading one model (e.g., only local_vlm_model)
        self.local_vlm_model = None
        self.local_llm_model = None

        if use_local_model:
            # self.local_vlm_model = LocalVLMModelCaller()
            if use_vllm:
                print("vllm")
                # self.local_llm_model = LocalLLMModelCaller_VLLM()
            else:
                print("transformer")
                self.local_llm_model = LocalLLMModelCaller()


        self.parser = ParserStage(use_api_model=use_api_model,
                                  api_model=api_model,
                                  use_local_model=use_local_model,
                                  local_vlm_model=self.local_vlm_model)
        self.insertion = InsertionStage()
        self.retrieval = RetrievalStage()
        self.extractor = ExtractorStage()
        self.translator = TranslatorStage(use_api_model=use_api_model,
                                          api_model=api_model,
                                          use_local_model=use_local_model,
                                          local_llm_model=self.local_llm_model)
        self.planner = PlannerStage(use_api_model=use_api_model,
                                    api_model=api_model,
                                    use_local_model=use_local_model,
                                    local_llm_model=self.local_llm_model)
        self.solver = SolverStage(use_api_model=use_api_model,
                                  api_model=api_model,
                                  use_vlm=True,
                                  use_local_model=use_local_model,
                                  local_vlm_model=self.local_vlm_model,
                                  local_llm_model=self.local_llm_model)

    def run_pipeline(self, stages=None):
        """Run the complete processing pipeline

        Args:
            stages: List of stages to run, if None then run all stages
            target_ids: List of specific IDs to process, if None then process all data
        """
        if stages is None:
            stages = ['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver']

        print("=" * 60)
        print(f"MemOracle Pipeline Started")
        print(f"Dataset: {self.dataset_config.dataset_name}")
        print(f"Stages to run: {', '.join(stages)}")
        print("=" * 60)

        # 1. Parser Stage
        if 'parser' in stages:
            self.parser.run(self.dataset_config)

        # 2. Insertion Stage
        if 'insertion' in stages:

            if not os.path.exists(self.dataset_config.parsed_output):
                print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
                print("Skipping insertion stage. Please run parser first.")
            else:
                self.insertion.run(self.dataset_config)

        # 3. Retrieval Stage
        if 'retrieval' in stages:
            if not os.path.exists(self.dataset_config.parsed_output):
                print(f"Warning: Parsed results file not found: {self.dataset_config.parsed_output}")
                print("Skipping retrieval stage. Please run parser first.")
            else:
                self.retrieval.run(self.dataset_config)

        # 4. Extractor Stage
        if 'extractor' in stages:
            if not os.path.exists(self.dataset_config.retrieved_output):
                print(f"Warning: Retrieved results file not found: {self.dataset_config.retrieved_output}")
                print("Skipping extractor stage. Please run retrieval first.")
            else:
                self.extractor.run(self.dataset_config)

        # 5. Translator Stage
        if 'translator' in stages:
            if not os.path.exists(self.dataset_config.extracted_output):
                print(f"Warning: Extracted results file not found: {self.dataset_config.extracted_output}")
                print("Skipping translator stage. Please run extractor first.")
            else:
                self.translator.run(self.dataset_config)

        # 6. Planner Stage
        if 'planner' in stages:
            if not os.path.exists(self.dataset_config.translated_output):
                print(f"Warning: Translated results file not found: {self.dataset_config.translated_output}")
                print("Skipping planner stage. Please run translator first.")
            else:
                self.planner.run(self.dataset_config)

        # 7. Solver Stage
        if 'solver' in stages:
            if not os.path.exists(self.dataset_config.planned_output):
                print(f"Warning: Planned results file not found: {self.dataset_config.planned_output}")
                print("Skipping solver stage. Please run planner first.")
            else:
                self.solver.run(self.dataset_config)

        print("=" * 60)
        print("MemOracle Pipeline Completed Successfully!")
        print("=" * 60)


def main():
    """Main function, process command line arguments and start pipeline"""

    # Create a command line argument parser
    arg_parser = argparse.ArgumentParser(
        description="MemOracle Pipeline - Automated meme analysis through symbolic reasoning",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Examples:
            python main.py --dataset FHM                           # Run complete pipeline
            python main.py --dataset FHM --stages parser           # Run only parser stage
            python main.py --dataset FHM --stages insertion retrieval  # Run specified stages
            """
    )

    arg_parser.add_argument(
        '--dataset',
        choices=['FHM', 'HarM', 'HarM-P','MultiOff'],
        help='Dataset name to process',
        default='FHM'
    )

    arg_parser.add_argument(
        '--mode',
        choices=['train', 'test'],
        help='Input format: train or test',
        default='train'
    )

    arg_parser.add_argument(
        '--use_openai_vl',
        action='store_true',
        default=False,
        help='Use OpenAI model for VL tasks'
    )

    arg_parser.add_argument(
        '--use_openai_llm',
        action='store_true',
        default=False,
        help='Use OpenAI model for LLM tasks'
    )

    arg_parser.add_argument(
        '--use_local_model',
        action='store_true',
        default=True,
        help='Use local models for inference'
    )

    arg_parser.add_argument(
        '--stages',
        nargs='+',
        choices=['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver'],
        help='Processing stages to run (default: run all stages)',
        # whole process
        default=['parser', 'insertion', 'retrieval', 'extractor', 'translator', 'planner', 'solver'],
        # step by step process
        # default=['parser'],
        # default=['insertion', 'retrieval','extractor']
        # default=['translator'],
        # default=['solver']
        # default=['planner']
    )

    args = arg_parser.parse_args()

    # Create and run pipeline
    pipeline = MemOraclePipeline(args.dataset, args.mode, args.use_openai_vl, args.use_openai_llm,
                                 args.use_local_model)
    pipeline.run_pipeline(args.stages)


if __name__ == "__main__":
    # mp.set_start_method("spawn", force=True)
    main()
