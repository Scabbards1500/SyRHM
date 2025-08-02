import os
import json
import base64
import requests
import argparse
import openai
from config import Config
from typing import Dict, List, Union, Optional

class QwenModelCaller:
    """通用的 Qwen 模型调用类"""

    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    def _prepare_messages(self, system_prompt: str, user_content: Union[str, List[Dict]], system_content_type: str = "text") -> List[Dict]:
        messages = [
            {
                "role": "system",
                "content": (
                    [{"type": system_content_type, "text": system_prompt}]
                    if system_content_type == "text"
                    else system_prompt
                )
            },
            {
                "role": "user",
                "content": (
                    [{"type": "text", "text": user_content}]
                    if isinstance(user_content, str)
                    else user_content
                )
            }
        ]
        return messages

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]], system_content_type: str = "text",
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None, **kwargs) -> Dict:
        messages = self._prepare_messages(system_prompt, user_content, system_content_type)
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": kwargs.get("top_p", 1),
            "seed": kwargs.get("seed", None),
            "stop": kwargs.get("stop", None),
            "frequency_penalty": kwargs.get("frequency_penalty", None),
            "presence_penalty": kwargs.get("presence_penalty", None),
        }
        if response_format:
            data["response_format"] = response_format

        try:
            response = requests.post(self.base_url, headers=self.headers, json=data)
            response.raise_for_status()
            result = response.json()
            response_content = result["choices"][0]["message"]["content"].strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            return json.loads(response_content)
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")

class ParserStage:
    """解析阶段：使用 Qwen 或 OpenAI 模型解析图片"""

    def __init__(self, use_openai=False):
        self.use_openai = use_openai
        self.limit_count = 100

        if not self.use_openai:
            self.model_caller = QwenModelCaller(
                api_key=Config.QWEN_API_KEY,
                base_url=Config.QWEN_BASE_URL,
                model=Config.QWEN_MODEL
            )
        else:
            if Config.OPENAI_API_KEY is None:
                raise ValueError("OPENAI_API_KEY not set.")
            self.openai_client = openai.OpenAI(
                api_key=Config.OPENAI_API_KEY,
                base_url=Config.OPENAI_BASE_URL or "https://api.openai.com/v1"
            )

    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def call_openai_multimodal(self, base64_image: str, img_text: str) -> dict:
        prompt = (
            "Please analyze this meme:Elements: all relevant people, objects, features in the image.Description: describe the content of this image"
        ) #  """
            # "You are a meme analysis assistant.Respond in English\n"
            # "1. Identify the main visual elements in the image (e.g., people, animals, objects, visual style).\n"
            # "   - Use short, neutral terms like 'dog', 'red bow', 'Hitler', 'monochrome'.\n"
            # "   - Do NOT include text overlays or abstract ideas.\n"
            # "\n"
            # "2. description: write a short, objective description of the image content and its meaning.\n"
            # "   - Begin with the people or objects shown in the image.\n"
            # "   - Include any **text visible in the image** as part of the description, and interpret how it relates to the visual content.\n"
            # "   - Be concise and factual — avoid emotional or subjective words.\n"
            # "   - Do NOT start with 'The meme' or 'This image'.\n"
            # "\n"
            # "Return ONLY a JSON object in the following format:\n"
            # '{"elements": [...], "description": "..."}'
            # """
        image_url = f"data:image/png;base64,{base64_image}"
        try:
            response = self.openai_client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": [
                        {"type": "image_url", "image_url": {"url": image_url}},
                        {"type": "text", "text": img_text}
                    ]}
                ],
                temperature=0.7,
                max_tokens=1024
            )
            raw = response.choices[0].message.content
            print(f"OpenAI response: {raw[:100]}...")
            return json.loads(raw)
        except Exception as e:
            print(f"OpenAI call failed: {e}")
            return {"elements": [], "description": ""}

    def generate_image_description(self, base64_image: str, img_text: str,id) -> dict:
        if self.use_openai:
            return self.call_openai_multimodal(base64_image, img_text)
        # system_prompt = (
        #     "You are a meme analysis assistant. You will be given a meme image and must extract its meaningful visual elements and describe its implied meaning. "
        #     "Your goal is to identify not only literal objects but also symbolic, humorous, or culturally suggestive references, especially those arising from interaction between text and image. "
        #     "Return only a JSON object with this structure:\n\n"
        #     '{"elements": [str] "description": "str" '
        #     "Rules:\n"
        #     "- literal in naming visual elements \n"
        #     "- Capture visual mislabeling or disguise if it contributes to theme \n"
        #     "- In the description, infer meaning from the *interaction between image and text*, especially if the combination of image and text creates suggestive, subversive, provocative, or culturally meaningful interpretations \n"
        #     "- Use concise, factual phrasing with cultural awareness\n"
        # )
        system_prompt = (
            "You are a meme analysis assistant. Your task is to analyze meme images and extract both visual elements AND their dynamic interactions, actions, and implied meanings. "
            "Focus on capturing the complete narrative, emotional context, and cultural significance of the meme.\n\n"
            "Return only a JSON object with this structure:\n"
            '{"elements": [str], "description": "str"}\n\n'
            "Analysis Guidelines:\n"
            "1. VISUAL ELEMENTS: Extract ALL relevant components including:\n"
            "   - Objects, people, animals, text overlays\n"
            "   - Actions, gestures, facial expressions, body language\n"
            "   - Spatial relationships, positioning, composition\n"
            "   - Visual effects, lighting, colors, mood\n"
            "   - Contextual details (background, setting, props)\n\n"
            "2. DESCRIPTION: Explain the complete meme narrative including:\n"
            "   - What is happening in the scene (actions, interactions)\n"
            "   - Emotional tone and atmosphere\n"
            "   - How text and image work together to create meaning\n"
            "   - Cultural references, humor, irony, or subversion\n"
            "   - Implied messages, social commentary, or hidden meanings\n"
            "   - Target audience and intended emotional response\n\n"
            "3. ANALYSIS APPROACH:\n"
            "   - Describe the scene as if explaining to someone who can't see it\n"
            "   - Capture both literal content AND symbolic/emotional significance\n"
            "   - Explain how visual elements contribute to the overall message\n"
            "   - Identify any cultural, political, or social commentary\n"
            "   - Note if the meme uses irony, satire, or unexpected juxtapositions\n\n"
        )
        user_content = [
            {"type": "text", "text": "Please analyze this meme carefully. Elements: extract relevant objects, especially those that contribute to the theme . Description: explain the meaning of the meme and hidden intent clearly."},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}},
            {"type": "text", "text": img_text}
        ]
        try:
            result = self.model_caller.call_model(
                system_prompt=system_prompt,
                user_content=user_content,
                temperature=1.0,
                response_format={"type": "json_object"}
            )
            return {
                "elements": result["elements"],
                "description": result["description"]
            }
        except Exception as e:
            print(f"Qwen call failed: {e},id:{id}")
            return {"elements": [], "description": ""}

    def run(self, dataset_config):
        print("--- Running Parser Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Using model: {'OpenAI GPT-4o' if self.use_openai else 'Qwen'}")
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
            img_filename = os.path.basename(item["image"] if dataset_config.dataset_name == "HarM" else item["img"])
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            if not os.path.exists(img_path):
                print(f"Missing image: {img_path}")
                continue

            print(f"Processing image {i+1}/{len(unprocessed_data)}: {img_path}")
            base64_img = self.encode_image_to_base64(img_path)
            img_text = item["text"]

            result = self.generate_image_description(base64_img, img_text,item["id"])
            # print(f"Generated description: {result['description'][:80]}...")

            output_item = {
                "id": item["id"],
                "img": item["image"] if dataset_config.dataset_name == "HarM" else item["img"],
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

# CLI 使用
if __name__ == "__main__":
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, required=True, help="数据集名称 (FHM/HarM/MAMI)")
    parser.add_argument("--use_openai", action="store_true", help="是否使用OpenAI GPT-4o模型")
    args = parser.parse_args()

    dataset = args.dataset
    config = DatasetConfig(dataset)
    stage = ParserStage(use_openai=args.use_openai)
    stage.run(config)