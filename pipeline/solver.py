import re

from config import Config
from utils.modle_caller import OpenAIVLModelCaller, QwenVLModelCaller, LocalVLMModelCaller
import base64
import json
import os
from prompts.solver.FHM_solver_prompt import solver_prompt as FHM_prompt
from prompts.solver.HarM_solver_prompt import solver_prompt as HarM_prompt
from prompts.solver.MAMI_solver_prompt import solver_prompt as MAMI_prompt


def get_default_label(dataset_name):
    """根据数据集类型获取默认label"""
    if dataset_name == "FHM":
        return 0
    elif dataset_name == "HarM":
        return [0, 0]
    else:  # MAMI
        return [0, 0, 0, 0, 0]


class SolverStage:

    def __init__(self, use_openai=False, use_vlm=False, use_local_model=False, local_vlm_model=None,
                 local_llm_model=None):
        self.use_openai = use_openai
        self.use_vlm = use_vlm
        self.use_local_model = use_local_model

        if self.use_local_model and self.use_vlm:
            self.model_caller = local_vlm_model
        elif self.use_local_model and self.use_vlm == False:
            self.model_caller = local_llm_model
        elif self.use_openai:
            self.model_caller = OpenAIVLModelCaller()
        else:
            self.model_caller = QwenVLModelCaller()

    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def get_solver_prompt(self, dataset_name: str):
        if dataset_name == "FHM":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]  # 必须是 0 或 1
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }

            return FHM_prompt,schema
        elif dataset_name == "HarM":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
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
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }

            return HarM_prompt,schema
        elif dataset_name == "MAMI":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "array",
                        "items": {
                            "type": "integer",
                            "enum": [0, 1]  # 每个维度只能是 0 或 1
                        },
                        "minItems": 5,
                        "maxItems": 5
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }

            return MAMI_prompt,schema
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def _build_solver_input_text(self, input_data: dict, dataset: str) -> str:
        # 基于新的 Planner/Translator 输出构建输入文本
        input_prompt = f"""
        Input (Canonical):
        - SymbolicDefinition:
        {json.dumps(input_data.get("Symbolic Definition", []), indent=2, ensure_ascii=False)}

        - TranslatedPremise:
        {json.dumps(input_data.get("Translated Premise", {}), indent=2, ensure_ascii=False)}

        - TranslatedStatement:
        {json.dumps(input_data.get("Translated Statement", {}), indent=2, ensure_ascii=False)}

        - StepByStepPlan:
        {json.dumps(input_data.get("Step by Step Plan", []), indent=2, ensure_ascii=False)}

        Instructions:
        Your task is to carry out a logical solution based on the StepByStepPlan.
        """

        if dataset == "FHM":
            prompt = FHM_prompt + input_prompt
            return prompt
        elif dataset == "HarM":
            prompt = HarM_prompt + input_prompt
            return prompt
        elif dataset == "MAMI":
            prompt = MAMI_prompt + input_prompt
            return prompt
        else:
            return ""

    def call_meme_harmful_solver_llm(self,schema, meme_input, solver_prompt, base64_img: str, dataset_config: str,
                                 temperature: float = 0.2, max_tokens: int = 4096) -> dict:
        input_data = meme_input

        if self.use_openai:
            # OpenAI需要base64格式
            image_url = f"data:image/png;base64,{base64_img}"
            user_content = [
                {"type": "text",
                 "text": solver_prompt + "\n" + self._build_solver_input_text(input_data, dataset_config.dataset_name)},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        else:
            # Qwen/本地模型直接传路径
            img_filename = os.path.basename(meme_input["img"])
            img_path = os.path.join(Config.DATASET_BASE_DIR if hasattr(Config, 'DATASET_BASE_DIR') else "dataset",
                                    dataset_config.dataset_name, "img", img_filename)
            user_content = [
                {"type": "text",
                 "text": solver_prompt + "\n" + self._build_solver_input_text(input_data, dataset_config.dataset_name)},
                {"type": "image", "image": img_path},
            ]

        try:
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt="You are an API. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if self.use_openai else None,
            )
            parsed = json.loads(result)

            return parsed
        except Exception as e:
            print(f"Model call error: {e}")
            return {
                "reasoning": "Failed to call model",
                "label": get_default_label(dataset_config.dataset_name),
                "confidence": 0.0,
                "solution": []
            }

    def call_meme_harmful_solver_vlm(self, meme_input, solver_prompt, base64_img: str, dataset_config: str,
                                     temperature: float = 0.2, max_tokens: int = 4096) -> dict:
        """
        VLM版本的meme有害性判断，允许模型直接参考图片做出最终判断
        保持与LLM版本相同的输入输出格式
        """
        input_data = meme_input

        if self.use_openai:
            # OpenAI需要base64格式
            image_url = f"data:image/png;base64,{base64_img}"
            user_content = [
                {"type": "text", "text": solver_prompt + "\n" + self._build_solver_input_text(
                    input_data,
                    dataset_config.dataset_name) + "\nNote: You now have direct access to the image. Please examine the image content and use it to enhance your analysis while following the StepByStepPlan."},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        else:
            img_filename = os.path.basename(meme_input["img"])
            image_path = os.path.join(dataset_config.image_dir, img_filename)
            # print(image_path)
            user_content = [
                {"type": "text", "text": solver_prompt + "\n" + self._build_solver_input_text(
                    input_data,
                    dataset_config.dataset_name) + "\nNote: You now have direct access to the image. Please examine the image content and use it to enhance your analysis while following the StepByStepPlan."},
                {"type": "image", "image": image_path},
            ]

        try:
            result = self.model_caller.call_model(
                system_prompt="You are an API. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            print(f"result:{result}")
            parsed = json.loads(json.dumps(result, ensure_ascii=False))
            return parsed
        except Exception as e:
            print(f"VLM Model call error: {e}")
            return {
                "reasoning": "Failed to call VLM model",
                "label": get_default_label(dataset_config.dataset_name),
                "confidence": 0.0,
                "solution": []
            }


    def call_meme_harmful_solver_with_retry(self,schema, meme_input, solver_prompt, base64_img, dataset_config,
                                            temperature: float = 0.5, max_tokens: int = 4096,
                                            max_retries: int = 3) -> dict:
        """带重试机制的meme有害性判断"""
        for attempt in range(max_retries):
            try:
                if self.use_vlm:
                    return self.call_meme_harmful_solver_vlm(meme_input, solver_prompt, base64_img, dataset_config,
                                                             temperature,
                                                             max_tokens)
                else:
                    return self.call_meme_harmful_solver_llm(schema,meme_input, solver_prompt, base64_img, dataset_config,
                                                         temperature, max_tokens)
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    # 最后一次尝试失败，返回默认结果
                    return {
                        "reasoning": f"All {max_retries} attempts failed: {str(e)}",
                        "label": get_default_label(dataset_config.dataset_name),
                        "confidence": 0.0,
                        "solution": [f"API调用失败，已重试{max_retries}次"]
                    }
                print(f"Retrying in 2 seconds...")
                import time
                time.sleep(2)  # 等待2秒后重试

    def run(self, dataset_config):
        """执行解决阶段，逐条处理并支持断点续跑"""
        print("--- Running Solver Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model and self.use_vlm:
            print(f"Using model: Local VLM ({Config.LOCAL_VLM_PATH})")
        elif self.use_openai:
            print(f"Using model: OpenAI")
        else:
            print(f"Using model: Qwen")
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
        print(f"Mode: {'VLM' if self.use_vlm else 'LLM'}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.solved_output), exist_ok=True)

        # 获取对应的 solver prompt
        solver_prompt,schema = self.get_solver_prompt(dataset_config.dataset_name)

        # 读取已完成的id和已完成的output（支持断点续跑）
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.solved_output):
            try:
                with open(dataset_config.solved_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # 读取规划结果数据
        with open(dataset_config.planned_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"跳过已完成: {item['id']}")
                continue

            img_filename = os.path.basename(item["img"])
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            if not os.path.exists(img_path):
                print(f"Missing image: {img_path}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']}) - {'VLM' if self.use_vlm else 'LLM'} mode")
            base64_img = self.encode_image_to_base64(img_path)

            # 根据模式选择不同的调用方法，使用重试机制
            result = self.call_meme_harmful_solver_with_retry(schema,item, solver_prompt, base64_img,
                                                              dataset_config)

            # 构建最终输出
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "label": result.get("label", get_default_label(dataset_config.dataset_name)),
                "solution": result.get("solution", []),
            }
            output.append(output_item)

            # 每处理一条就保存一次，防止崩溃丢失进度
            with open(dataset_config.solved_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Solver stage completed. Results saved to: {dataset_config.solved_output}")
        print("--- Solver Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="MAMI", help="数据集名称 (FHM/HarM/MAMI)")
    parser.add_argument("--use_openai", action="store_true", help="是否使用OpenAI模型")
    parser.add_argument("--use_vlm", action="store_true", help="是否使用VLM模式（直接参考图片）")
    parser.add_argument("--use_local_model", action="store_true", help="是否使用本地模型")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")

    # 初始化本地模型（如果需要）
    local_vlm_model = None
    if args.use_local_model and args.use_vlm:
        local_vlm_model = LocalVLMModelCaller()

    solver = SolverStage(use_openai=args.use_openai, use_vlm=args.use_vlm,
                         use_local_model=args.use_local_model, local_vlm_model=local_vlm_model)
    solver.run(config)