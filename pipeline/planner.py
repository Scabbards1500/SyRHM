import json
import os
from prompts.planner.with_retrieved.FHM_planner_prompt import planner_prompt as FHM_prompt
from prompts.planner.with_retrieved.HarM_planner_prompt import planner_prompt as MMF_prompt
from prompts.planner.with_retrieved.MAMI_planner_prompt import planner_prompt as MAMI_prompt
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller


# clean_input 不再需要，因为我们现在直接处理新的数据结构


class PlannerStage:
    """规划阶段：基于符号逻辑生成推理计划"""

    def __init__(self, use_openai=False, use_local_model=False, local_llm_model=None, local_vlm_model=None):
        self.use_openai = use_openai
        self.use_local_model = use_local_model

        if self.use_local_model:
            self.model_caller = local_llm_model
        elif self.use_openai:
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

    def generate_step_by_step_plan(self, item_data, planner_prompt, temperature=0.7, max_tokens=2048) -> dict:
        """生成 step-by-step 计划，分析 query image 中的内容"""
        schema = {
            "type": "object",
            "properties": {
                "step_by_step_plan": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 6,
                    "maxItems": 10
                }
            },
            "required": ["step_by_step_plan"],
            "additionalProperties": False
        }

        try:
            # 构建专门用于生成 step-by-step 计划的提示词
            prompt = f"""
            Please derive a step-by-step plan using the First-OrderLogic rule for determining the conclusion based on the context.


            Input Data:
            {json.dumps(item_data, indent=2, ensure_ascii=False)}

            Requirements:
            1. Begin with an analysis of the symbolic definitions and what concepts or stereotypes they represent.
            2. Then, analyze the logical structure of the translated premise (e.g., implications, contradictions).
            3. Examine the query image in relation to the premise, focusing on symbolic alignment or violations.
            4. Evaluate the logical connection between premise and statement: Are they logically consistent? Is there any contradiction?
            5. Build your steps in a way that each step logically leads to the next.
            6. Emphasize first-order logic concepts such as implication, negation, conjunction, and quantifiers when appropriate.


            IMPORTANT: You must respond with ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.

            Generate 6-8 logical steps that systematically analyze the query image content.
            The Hints for the plan: 
             -Analyze the symbolic definitions to understand the domain concepts
             -Examination the translated premise to understand the context and related information",
             -Compare with retrieved memes using Universal/Existential Instantiation",
             -Apply symbolic_context using Modus Tollens to test hate speech criteria",
             -Conclusion 
            You can use consistent FOL notation (∀, ∃, ∧, ∨, →) to make your plan more logical.
            Expected Output Format:
            {{
                "step_by_step_plan": [
                    "Step 1: ...",
                    "Step 2: ...",
                    ...
                    "Step N: Conclude ..... "
                ]
            }}
            """
            prompt = prompt + planner_prompt
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt="You are an API that generates step-by-step analysis plans. You must respond ONLY with a valid JSON object in the exact format specified. Do not include any explanations, markdown, or additional text outside the JSON object.",
                user_content=prompt,
                temperature=temperature,  # 降低温度以获得更一致的输出
                max_tokens=max_tokens
            )
            parsed = json.loads(result)
            return parsed
        except Exception as e:
            print(f"Error generating step-by-step plan: {e}")
            return {"step_by_step_plan": ["ERROR: Could not generate step-by-step plan"]}

    def run(self, dataset_config):
        """执行规划阶段，逐条处理并支持断点续跑"""
        print("--- Running Planner Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local LLM ({Config.LOCAL_LLM_PATH})")
        else:
            print(f"Using model: {'OpenAI' if self.use_openai else 'Qwen'}")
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
                # 生成 step-by-step 计划
                result = self.generate_step_by_step_plan(item, planner_prompt)
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": item.get("Symbolic Definition", []),
                    "Translated Premise": item.get("Translated Premise", {}),
                    "Translated Statement": item.get("Translated Statement", {}),
                    "Step by Step Plan": result.get("step_by_step_plan", [])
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
                    "Symbolic Definition": item.get("Symbolic Definition", []),
                    "Translated Premise": item.get("Translated Premise", {}),
                    "Translated Statement": item.get("Translated Statement", {}),
                    "Step by Step Plan": ["ERROR: Could not generate plan"]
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