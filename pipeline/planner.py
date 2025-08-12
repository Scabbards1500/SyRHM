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
        
        # 构建新的输入格式，包含 Symbolic Definition, Translated Premise, Translated Statement
        prompt = planner_prompt + f"""
                Input:
                Symbolic Definition = {json.dumps(input_data.get("Symbolic Definition", []), indent=2, ensure_ascii=False)}\n
                Translated Premise = {json.dumps(input_data.get("Translated Premise", {}), indent=2, ensure_ascii=False)}\n
                Translated Statement = {json.dumps(input_data.get("Translated Statement", {}), indent=2, ensure_ascii=False)}\n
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
            return {"step_by_step_plan": []}

    def generate_step_by_step_plan(self, item_data, planner_prompt) -> dict:
        """生成 step-by-step 计划，分析 query image 中的内容"""
        try:
            # 构建专门用于生成 step-by-step 计划的提示词
            prompt = f"""
            Based on the following symbolic information, generate a detailed step-by-step plan to analyze the query image content and determine if it contains harmful content.
            
            Input Data:
            {json.dumps(item_data, indent=2, ensure_ascii=False)}
            
            Requirements:
            1. Analyze the query image step by step
            2. Consider the symbolic definitions and translated logic
            3. Examine the premise information and related images
            4. Evaluate the statement against the context
            5. Provide clear, logical reasoning steps
            6. Each step should build upon the previous one
            
            IMPORTANT: You must respond with ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.
            
            Expected Output Format (copy this exactly and fill in your steps):
            {{
                "step_by_step_plan": [
                    "Step 1: Analyze the symbolic definitions to understand the domain concepts",
                    "Step 2: Examine the translated premise to understand the context and related information",
                    "Step 3: Analyze the translated statement to understand what we're evaluating",
                    "Step 4: Compare the statement against the premise using symbolic logic",
                    "Step 5: Apply the symbolic definitions to interpret the relationships",
                    "Step 6: Make a reasoned conclusion based on the symbolic analysis"
                ]
            }}
            
            Generate 6-8 logical steps that systematically analyze the query image content.
            """
            
            result = self.model_caller.call_model(
                system_prompt="You are an API that generates step-by-step analysis plans. You must respond ONLY with a valid JSON object in the exact format specified. Do not include any explanations, markdown, or additional text outside the JSON object.",
                user_content=prompt,
                temperature=0.1,  # 降低温度以获得更一致的输出
                max_tokens=1024
            )
            
            try:
                if hasattr(result, 'choices'):
                    raw_text = result.choices[0].message.content
                elif isinstance(result, dict) and 'choices' in result:
                    raw_text = result['choices'][0]['message']['content']
                else:
                    raw_text = str(result)
                
                # 清理和修复 JSON 格式
                raw_text = raw_text.strip()
                
                # 尝试直接解析
                try:
                    parsed = json.loads(raw_text)
                    return parsed
                except json.JSONDecodeError:
                    # 如果标准 JSON 解析失败，尝试修复常见问题
                    try:
                        # 替换常见的 JSON 问题
                        fixed_text = raw_text.replace("'", '"')  # 单引号替换为双引号
                        fixed_text = fixed_text.replace(""", '"').replace(""", '"')  # 智能引号
                        fixed_text = fixed_text.replace("'", "'").replace("'", "'")  # 智能单引号
                        
                        parsed = json.loads(fixed_text)
                        return parsed
                    except json.JSONDecodeError:
                        # 如果还是失败，尝试使用 ast.literal_eval
                        try:
                            import ast
                            parsed = ast.literal_eval(raw_text)
                            if isinstance(parsed, dict) and "step_by_step_plan" in parsed:
                                return parsed
                            else:
                                # 如果不是期望的格式，尝试构造
                                return {"step_by_step_plan": [str(parsed)] if parsed else ["ERROR: Invalid format"]}
                        except (ValueError, SyntaxError):
                            # 最后尝试安全解析
                            from utils.clean_data import safe_json_parse
                            parsed = safe_json_parse(raw_text, None)
                            if parsed and isinstance(parsed, dict) and "step_by_step_plan" in parsed:
                                return parsed
                            else:
                                # 如果都失败，返回错误信息
                                print(f"\n❌ JSON decode error in step-by-step plan generation!")
                                print(f"Raw LLM output:\n{raw_text}")
                                print(f"Exception: {e}\n")
                                return {"step_by_step_plan": ["ERROR: Could not parse step-by-step plan"]}
                                
            except Exception as e:
                print(f"Error parsing step-by-step plan: {e}")
                return {"step_by_step_plan": ["ERROR: Could not parse step-by-step plan"]}
                
        except Exception as e:
            print(f"Error generating step-by-step plan: {e}")
            return {"step_by_step_plan": ["ERROR: Could not generate step-by-step plan"]}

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