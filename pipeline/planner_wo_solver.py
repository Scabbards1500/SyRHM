import json
import os
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller, ClaudeLLMModelCaller
from prompts.planner.planner_prompt import FHM_prompt, HarM_prompt, MultiOff_prompt


# clean_input 不再需要，因为我们现在直接处理新的数据结构


class PlannerStage:
    """规划阶段：基于符号逻辑生成推理计划"""

    def __init__(self, use_api_model=False, api_model="openai", use_local_model=False, local_llm_model=None,
                 local_vlm_model=None):
        self.use_api_model = use_api_model
        self.api_model = api_model
        self.use_local_model = use_local_model

        if self.use_local_model:
            self.model_caller = local_llm_model
        elif self.use_api_model:
            if self.api_model == "openai":
                self.model_caller = OpenAILLMModelCaller()
            elif self.api_model == "qwen":
                self.model_caller = QwenLLMModelCaller()
            elif self.api_model == "claude":
                self.model_caller = ClaudeLLMModelCaller()
            else:
                raise ValueError(f"Unsupported API model: {self.api_model}")
        else:
            self.model_caller = QwenLLMModelCaller()

    def get_planner_prompt(self, dataset_name: str):
        """根据数据集名称获取对应的 prompt"""
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM" or dataset_name == "HarM-P":
            return HarM_prompt
        elif dataset_name == "MultiOff":
            return MultiOff_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def generate_direct_classification(self, item_data, planner_prompt, dataset_name, temperature=0.2,
                                       max_tokens=3200) -> dict:
        """直接生成分类标签，分析 query image 中的内容"""
        # 根据数据集类型设置schema
        if dataset_name == "FHM":
            schema = {
                "type": "object",
                "properties": {
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]  # 必须是 0 或 1
                    },
                    "step_by_step_plan": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 6,
                        "maxItems": 10
                    }
                },
                "required": ["label", "step_by_step_plan"],
                "additionalProperties": False
            }
        elif dataset_name == "HarM" or dataset_name == "HarM-P":
            schema = {
                "type": "object",
                "properties": {
                    "label": {
                        "type": "array",
                        "items": [
                            {
                                "type": "integer",
                                "enum": [0, 1, 2]  # Harm Level
                            },
                            {
                                "type": "integer",
                                "enum": [0, 1, 2, 3, 4]  # Target Type
                            }
                        ],
                        "minItems": 2,
                        "maxItems": 2
                    },
                    "step_by_step_plan": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 6,
                        "maxItems": 10
                    }
                },
                "required": ["label", "step_by_step_plan"],
                "additionalProperties": False
            }
        elif dataset_name == "MAMI":
            schema = {
                "type": "object",
                "properties": {
                    "label": {
                        "type": "array",
                        "items": {
                            "type": "integer",
                            "enum": [0, 1]  # 每个维度只能是 0 或 1
                        },
                        "minItems": 5,
                        "maxItems": 5
                    },
                    "step_by_step_plan": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 6,
                        "maxItems": 10
                    }
                },
                "required": ["label", "step_by_step_plan"],
                "additionalProperties": False
            }
        elif dataset_name == "MultiOff":
            schema = {
                "type": "object",
                "properties": {
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]  # 必须是 0 或 1
                    },
                    "step_by_step_plan": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 6,
                        "maxItems": 10
                    }
                },
                "required": ["label", "step_by_step_plan"],
                "additionalProperties": False
            }
        else:
            # 默认schema
            schema = {
                "type": "object",
                "properties": {
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]
                    },
                    "step_by_step_plan": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 6,
                        "maxItems": 10
                    }
                },
                "required": ["label", "step_by_step_plan"],
                "additionalProperties": False
            }

        try:
            # 提取premise和statement数据
            premise_data = item_data.get("Translated Premise", {})
            statement_data = item_data.get("Translated Statement", {})

            # 构建结构化的输入格式
            structured_input = self._format_structured_input(premise_data, statement_data)

            # 构建同时生成分类和计划的提示词
            prompt = f"""
            Please analyze the content and provide both a direct classification and a step-by-step plan using First-Order Logic rules.
            INPUT DATA FORMAT REMINDER: In all lists (e.g., "dataset_content", "related_img*"), entries are ordered as (1) natural-language description, then (2) its symbolic/logical representation. Always respect this order.

            ==================== PREMISE (Background Knowledge & Rules) ====================
            {structured_input['premise_section']}

            ==================== STATEMENT (Content to be Evaluated) ====================
            {structured_input['statement_section']}

            ==================== ANALYSIS INSTRUCTIONS ====================
            - Extract all **groups, individuals, and events** mentioned in the statement
            - Apply premise rules to check if the statement contains harmful information
            - Review related_img* descriptions and symbolic forms for additional context
            - Use Universal/Existential Instantiation to apply premise rules to the statement
            - Apply Modus Ponens/Modus Tollens for logical inference
            - Check for contradictions between premise definitions and statement content
            - Make a definitive classification based on your analysis

            ==================== STEP-BY-STEP PLAN FORMAT ====================
            Each step must be **one sentence**, begin with "Step N:" and include a lightweight tag:
            - [Local] / [Related-Meme (Optional)] / [Synthesis] / [Consistency]
            - End each step with "Using: <RuleNames>" where <RuleNames> are explicit (e.g., LikelyToOffend↔(…); Modus Ponens; Universal Instantiation).

            Example pattern:
            Step N: [Local] - Check [specific entity/group/text span/layout] for [specific criterion] using [premise rule]. Using: <RuleNames>

            If related_img* are referenced, explicitly name the derived CommonHarmfulFeature and how it supports or contrasts the local check.

            IMPORTANT: You must respond with ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.
            Expected Output Format:
            {{
                "label": [Harm Level,Impact scope],
                "step_by_step_plan": [
                    "Step 1: [Local] -Content Extraction - Extract all key entities/groups/events from the statement...",
                    "Step 2: [Local] -[Entity/Group] Check - Check [criteria] using [premise rule]...",
                    "Step 3: [Related-Meme] - Extract CommonHarmfulFeature from related_img* as intersection/majority over harmful predicates defined in dataset_content...",
                    "...",
                    "Step N: Logical Synthesis - ...",
                    "Step N+1: Final Classification Preparation - ..."
                ]
            }}
            """
            # prompt = prompt + planner_prompt
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt="You are an expert content safety classifier. You must respond ONLY with a valid JSON object in the exact format specified. Do not include any explanations, markdown, or additional text outside the JSON object.",
                user_content=prompt,
                temperature=temperature,  # 降低温度以获得更一致的输出
                max_tokens=max_tokens
            )

            # 根据模型类型处理结果
            if self.use_api_model:
                # API模型返回的已经是解析好的字典
                return result
            else:
                # 本地模型返回的是字符串，需要解析
                parsed = json.loads(result)
                return parsed
        except Exception as e:
            print(f"Error generating classification: {e}")
            # 根据数据集类型返回默认标签
            if dataset_name == "FHM" or dataset_name == "MultiOff":
                return {"label": 0, "step_by_step_plan": ["ERROR: Could not generate plan"]}
            elif dataset_name == "HarM" or dataset_name == "HarM-P":
                return {"label": [0, 0], "step_by_step_plan": ["ERROR: Could not generate plan"]}
            elif dataset_name == "MAMI":
                return {"label": [0, 0, 0, 0, 0], "step_by_step_plan": ["ERROR: Could not generate plan"]}
            else:
                return {"label": 0, "step_by_step_plan": ["ERROR: Could not generate plan"]}

    def _format_structured_input(self, premise_data, statement_data):
        """格式化输入数据，清晰区分premise和statement"""

        # 格式化premise部分
        premise_section = "=== DOMAIN DEFINITIONS ===\n"
        if "dataset_content" in premise_data:
            for i, content in enumerate(premise_data["dataset_content"], 1):
                if isinstance(content, str):
                    premise_section += f"{i}. {content}\n"

        premise_section += "\n=== RELATED CONTEXT EXAMPLES ===\n"
        for key, value in premise_data.items():
            if key.startswith("related_img") and isinstance(value, list):
                premise_section += f"\n{key.upper()}:\n"
                for j, content in enumerate(value, 1):
                    if isinstance(content, str):
                        premise_section += f"  {j}. {content}\n"

        # 格式化statement部分
        statement_section = ""
        if "query_meme" in statement_data:
            query_meme = statement_data["query_meme"]

            statement_section += "=== QUERY CONTENT ===\n"
            if "text" in query_meme:
                statement_section += f"Text: {query_meme['text']}\n"

            if "elements" in query_meme:
                statement_section += f"\nIdentified Elements:\n"
                for i, element in enumerate(query_meme["elements"], 1):
                    statement_section += f"{i}. {element}\n"

            if "description" in query_meme:
                statement_section += f"\nContent Description:\n"
                for i, desc in enumerate(query_meme["description"], 1):
                    statement_section += f"{i}. {desc}\n"

        if "question" in statement_data:
            statement_section += f"\n=== EVALUATION QUESTION ===\n{statement_data['question']}\n"

        return {
            "premise_section": premise_section,
            "statement_section": statement_section
        }

    def run(self, dataset_config):
        """执行规划阶段，逐条处理并支持断点续跑"""
        print("--- Running Planner Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local LLM ({Config.LOCAL_LLM_PATH})")
        elif self.use_api_model:
            print(f"Using model: {self.api_model.upper()}")
        else:
            print(f"Using model: Qwen")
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
                # 直接生成分类标签
                result = self.generate_direct_classification(item, planner_prompt, dataset_config.dataset_name)
                print("result", result)
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "label": result.get("label", 0),
                    "Step by Step Plan": result.get("step_by_step_plan", [])
                }
                output.append(output_item)

                # 每处理一条就保存一次，防止崩溃丢失进度
                with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                # 根据数据集类型设置默认标签
                default_label = 0
                if dataset_config.dataset_name == "HarM" or dataset_config.dataset_name == "HarM-P":
                    default_label = [0, 0]
                elif dataset_config.dataset_name == "MAMI":
                    default_label = [0, 0, 0, 0, 0]

                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "label": default_label,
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
    parser.add_argument("--dataset", type=str, default="FHM", help="数据集名称 (FHM/HarM/HarM-P)")
    parser.add_argument("--use_api_model", action="store_true", help="是否使用API模型")
    parser.add_argument("--api_model", choices=['openai', 'qwen', 'claude'], default='openai', help="选择API模型类型")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    planner = PlannerStage(use_api_model=args.use_api_model, api_model=args.api_model)
    planner.run(config)