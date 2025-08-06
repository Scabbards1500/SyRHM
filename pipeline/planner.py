import json
import os
from prompts.planner.with_retrieved.FHM_planner_prompt import planner_prompt as FHM_prompt
from prompts.planner.with_retrieved.HarM_planner_prompt import planner_prompt as MMF_prompt
from prompts.planner.with_retrieved.MAMI_planner_prompt import planner_prompt as MAMI_prompt
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller
from utils.clean_data import clean_input


class PlannerStage:
    """规划阶段：基于符号逻辑生成推理计划"""

    def __init__(self, use_openai=False):
        self.use_openai = use_openai
        if self.use_openai:
            self.model_caller = OpenAILLMModelCaller()
        else:
            self.model_caller = QwenLLMModelCaller()

    def get_planner_prompt(self, dataset_name: str):
        """根据数据集名称获取对应的 prompt"""
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM":
            return MMF_prompt
        elif dataset_name == "MAMI":
            return MAMI_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def call_meme_harmful_planner(self, meme_input, planner_prompt,
                                  temperature: float = 0.2,
                                  max_tokens: int = 1024) -> dict:
        input_data = meme_input
        input_data["retrieved"] = clean_input(input_data["retrieved"])
        prompt = planner_prompt + f"""
                Input:
                symbolic_description = {input_data.get("symbolic_description", "")}\n
                elements = {input_data.get("elements", "")}\n
                retrieved = {input_data.get("retrieved", "")}\n
                symbolic_context = {input_data.get("symbolic_context", "")}\n
                """
        try:
            result = self.model_caller.call_model(
                system_prompt="You are an API. Respond ONLY with a valid JSON object and nothing else.",
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return result
        except Exception as e:
            print(f"Model call error: {e}")
            return {"symbolic_plan": []}

    def run(self, dataset_config):
        """执行规划阶段，逐条处理并支持断点续跑"""
        print("--- Running Planner Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.translated_output}")
        print(f"Output: {dataset_config.planned_output}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.planned_output), exist_ok=True)

        # 获取对应的 planner prompt
        planner_prompt = self.get_planner_prompt(dataset_config.dataset_name)

        # 读取已完成的id（支持断点续跑）
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.planned_output):
            try:
                with open(dataset_config.planned_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # 读取翻译结果数据
        with open(dataset_config.translated_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"跳过已完成: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                result = self.call_meme_harmful_planner(item, planner_prompt)
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "symbolic_description": item["symbolic_description"],
                    "symbolic_plan": result.get("symbolic_plan", []),
                    "elements": item.get("elements", []),
                    "retrieved": item["retrieved"],
                    "symbolic_context": item["symbolic_context"]
                }
                output.append(output_item)

                # 每处理一条就保存一次，防止崩溃丢失进度
                with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "symbolic_description": item.get("symbolic_description", {}),
                    "symbolic_plan": [],
                    "elements": item.get("elements", []),
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": item.get("symbolic_context", "")
                }
                output.append(output_item)

                # 保存包含错误信息的结果
                with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Planner stage completed. Results saved to: {dataset_config.planned_output}")
        print("--- Planner Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="MAMI", help="数据集名称 (FHM/HarM/MAMI)")
    parser.add_argument("--use_openai", action="store_true", help="是否使用OpenAI模型")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    planner = PlannerStage(use_openai=args.use_openai)
    planner.run(config)