import os
import json
import base64
import argparse
from config import Config
from utils.modle_caller import QwenVLModelCaller, OpenAIVLModelCaller, LocalVLMModelCaller, ClaudeVLModelCaller,InternVLModelCaller
from prompts.parser.parser_prompt import system_prompt,user_content_text
from io import BytesIO
from PIL import Image
from utils.clean_data import *

class ParserStage:
    """解析阶段：使用 Qwen 或 OpenAI 模型解析图片"""

    def __init__(self, use_api_model=False, api_model="openai", use_local_model=False, local_vlm_model=None):
        self.use_api_model = use_api_model
        self.api_model = api_model
        self.use_local_model = use_local_model
        self.limit_count = 6

        if self.use_local_model:
            self.model_caller = local_vlm_model
        elif self.use_api_model:
            if self.api_model == "openai":
                self.model_caller = OpenAIVLModelCaller()
            elif self.api_model == "qwen":
                self.model_caller = QwenVLModelCaller()
            elif self.api_model == "claude":
                self.model_caller = ClaudeVLModelCaller()
            elif self.api_model == "intern":
                self.model_caller = InternVLModelCaller()
            else:
                raise ValueError(f"Unsupported API model: {self.api_model}")
        else:
            self.model_caller = QwenVLModelCaller()

    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def generate_image_description(self, img_input, img_text: str, id) -> dict:

        if self.use_api_model and self.api_model == "openai":
            image_url = f"data:image/png;base64,{img_input}"
            user_content = [
                {"type": "text",
                 "text": user_content_text},
                {"type": "image_url", "image_url": {"url": image_url}},
                {"type": "text", "text": img_text}
            ]
            try:
                result = self.model_caller.call_model(
                    system_prompt=system_prompt,
                    user_content=user_content,
                    temperature=0.7,
                    max_tokens=1024,
                    response_format={"type": "json_object"}
                )
                return {
                    "elements": result.get("elements", []),
                    "description": result.get("description", "")
                }
            except Exception as e:
                print(f"OpenAI call failed: {e}, id:{id}")
                return {"elements": [], "description": ""}
        else:

            user_content = [
                {"type": "text","text": "Please analyze this meme carefully. Elements: extract relevant objects in the image, especially those that contribute to the theme. Description: explain the meaning of the meme and hidden intent clearly."},
                {"type": "text","text": user_content_text},
                {"type": "image", "image": img_input},  # ← 路径或 PIL.Image，绝对不要传 base64
                {"type": "text", "text": img_text}
            ]
            try:
                result = self.model_caller.call_model(
                    # schema=schema,
                    system_prompt=system_prompt,
                    user_content=user_content,
                    temperature=0.7,
                    response_format={"type": "json_object"}
                )
                # print("result:", result)
                result = process_model_response_simple(result)

                # 根据模型类型处理结果
                if self.use_api_model:
                    # API模型返回的已经是解析好的字典
                    processed_result = result
                else:
                    # 本地模型返回的是字符串，需要解析
                    processed_result = json.loads(json.dumps(result, ensure_ascii=False))

                return {
                    "elements": processed_result.get("elements", []),
                    "description": processed_result.get("description", "")
                }
            except Exception as e:
                # print(f"result: {result}")
                print(f"Model call failed: {e},id:{id}")
                return {"elements": [], "description": ""}

    def run(self, dataset_config):
        print("--- Running Parser Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local VLM ({Config.LOCAL_VLM_PATH})")
        elif self.use_api_model:
            print(f"Using model: {self.api_model.upper()}")
        else:
            print(f"Using model: Qwen")
        print(f"Input: {dataset_config.input_path}")
        print(f"Output: {dataset_config.parsed_output}")
        os.makedirs(os.path.dirname(dataset_config.parsed_output), exist_ok=True)

        # 读取输入数据
        with open(dataset_config.input_path, "r", encoding="utf-8") as f:
            data = [json.loads(line) for line in f if line.strip()]

        # 读取已处理的输出文件（如果存在）
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.parsed_output):
            try:
                with open(dataset_config.parsed_output, "r", encoding="utf-8") as f:
                    output = json.load(f)
                finished_ids = {item["id"] for item in output}
                print(f"Found existing output with {len(finished_ids)} processed items")
            except Exception as e:
                print(f"Error reading existing output: {e}")
                output = []

        # 过滤出未处理的数据
        unprocessed_data = [item for item in data if item["id"] not in finished_ids]
        print(f"Total items: {len(data)}, Already processed: {len(finished_ids)}, To process: {len(unprocessed_data)}")

        if not unprocessed_data:
            print("All items already processed. Parser stage completed.")
            return
        count = 0
        # 处理未处理的数据
        for i, item in enumerate(unprocessed_data):
            img_filename = os.path.basename(item["image"] if dataset_config.dataset_name == "HarM" or dataset_config.dataset_name == "HarM-P" else item["img"])
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            if not os.path.exists(img_path):
                print(f"Missing image: {img_path}")
                continue

            print(f"Processing image {i + 1}/{len(unprocessed_data)}: {img_path}")
            base64_img = self.encode_image_to_base64(img_path)
            img_text = item["text"]
            if self.use_api_model and self.api_model == "openai":
                base64_img = self.encode_image_to_base64(img_path)  # ✅ 只有 OpenAI 需要 base64
                img_input = base64_img
            else:
                # ✅ Qwen/本地：直接传路径或 PIL.Image
                # 如果你喜欢 PIL.Image，也可以改成：
                # img_input = Image.open(img_path).convert("RGB")
                img_input = img_path
            result = self.generate_image_description(img_input, img_text, item["id"])
            # print(f"Generated description: {result['description'][:80]}...")

            output_item = {
                "id": item["id"],
                "img": item["image"] if dataset_config.dataset_name == "HarM" or dataset_config.dataset_name == "HarM-P" else item["img"],
                "label": item.get("label", item.get("labels", 0)),
                "text": item["text"],
                "elements": result["elements"],
                "description": result["description"]
            }
            output.append(output_item)

            # 实时保存，避免数据丢失
            with open(dataset_config.parsed_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)
            count += 1
            if count >= self.limit_count:
                print(f"Limit reached: {count} items")
                break

        print(f"Parser stage completed. Total processed: {len(output)} items")
        print(f"Output saved to: {dataset_config.parsed_output}")
        print("--- Parser Stage Finished ---\n")


# CLI 使用a
if __name__ == "__main__":
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, required=True, help="数据集名称 (FHM/HarM/MAMI/MultiOff/HarM-P)")
    parser.add_argument("--use_api_model", action="store_true", help="是否使用API模型")
    parser.add_argument("--api_model", choices=['openai', 'qwen', 'claude'], default='openai', help="选择API模型类型")
    args = parser.parse_args()

    dataset = args.dataset
    config = DatasetConfig(dataset)
    stage = ParserStage(use_api_model=args.use_api_model, api_model=args.api_model)
    stage.run(config)
