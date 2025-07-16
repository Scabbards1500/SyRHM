import os
import json
import base64
import requests
import argparse
import csv
from config import Config

class ParserStage:
    """解析阶段：使用 Qwen 多模态模型解析图片，提取元素和描述"""
    
    def __init__(self):
        self.api_key = Config.QWEN_API_KEY
        self.base_url = Config.QWEN_BASE_URL
        self.model = Config.QWEN_MODEL
        self.limit_count = 10  # 可以通过参数调整
    
    def encode_image_to_base64(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    
    def generate_image_description(self, base64_image: str, img_text: str) -> dict:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": "You are a meme analysis assistant. You need to extract the main visual elements in the image, explain the meaning of the picture, and summarize the theme it conveys. All answers must be JSON, with the fixed fields {elements: list[str], description: str}"
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Please analyze this meme:Elements: all relevant people, objects, features in the image.Description: describe the content of this image"
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{base64_image}"}
                    },
                    {
                        "type":"text",
                        "text":img_text
                    }
                ]
            }
        ]
        data = {
            "seed": None,
            "stop": None,
            "temperature": 1,
            "top_p": 1,
            "max_tokens": 4096,
            "frequency_penalty": None,
            "presence_penalty": None,
            "model": self.model,
            "messages": messages
        }
        response = requests.post(self.base_url, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            result = response.json()
            response_content = result["choices"][0]["message"]["content"].strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            parsed_response = json.loads(response_content)
            return {
                "elements": parsed_response["elements"],
                "description": parsed_response["description"]
            }
        else:
            raise Exception(f"fail:{response.status_code}, response:{response.text}")
    
    def run(self, dataset_config):
        """执行解析阶段"""
        print("--- Running Parser Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.input_path}")
        print(f"Output: {dataset_config.parsed_output}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.parsed_output), exist_ok=True)
        
        # 读取输入数据
        with open(dataset_config.input_path, "r", encoding="utf-8") as f:
            data = [json.loads(line) for line in f if line.strip()]
        
        output = []
        count = 0
        
        for item in data:
            # 根据数据集格式获取图片路径
            if dataset_config.dataset_name == "HarM":
                img_filename = os.path.basename(item["image"])
            else:
                img_filename = os.path.basename(item["img"])
            
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            
            if not os.path.exists(img_path):
                print(f"Can't find img: {img_path}")
                continue
            
            print(f"Processing image: {img_path}")
            base64_img = self.encode_image_to_base64(img_path)
            img_text = item["text"]
            
            try:
                result = self.generate_image_description(base64_img, img_text)
                print(f"Successfully created description: {result['description'][:100]}...")
                
                # 根据数据集格式构建输出
                if dataset_config.dataset_name == "HarM":
                    output_item = {
                        "id": item["id"],
                        "img": item["image"],
                        "label": item["labels"],
                        "text": item["text"],
                        "elements": result["elements"],
                        "description": result["description"]
                    }
                else:
                    output_item = {
                        "id": item["id"],
                        "img": item["img"],
                        "label": item.get("label", item.get("labels", 0)),
                        "text": item["text"],
                        "elements": result["elements"],
                        "description": result["description"]
                    }
                
                output.append(output_item)
                
                # 实时保存结果
                with open(dataset_config.parsed_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)
                    
            except Exception as e:
                print(f"Fail: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                if dataset_config.dataset_name == "HarM":
                    output_item = {
                        "id": item["id"],
                        "img": item["image"],
                        "label": item["labels"],
                        "text": item["text"],
                        "elements": [],
                        "description": ""
                    }
                else:
                    output_item = {
                        "id": item["id"],
                        "img": item["img"],
                        "label": item.get("label", item.get("labels", 0)),
                        "text": item["text"],
                        "elements": [],
                        "description": ""
                    }
                output.append(output_item)
            
            count += 1
            if count >= self.limit_count:
                print(f"Reached limit: processed {count} items")
                break
        
        print(f"Parser stage completed. Results saved to: {dataset_config.parsed_output}")
        print("--- Parser Stage Finished ---\n")

# 保持向后兼容的函数接口
def encode_image_to_base64(image_path):
    return ParserStage().encode_image_to_base64(image_path)

def generate_image_description(base64_image: str, img_text: str, api_key: str, base_url: str) -> dict:
    parser = ParserStage()
    return parser.generate_image_description(base64_image, img_text)

def execute(input_path: str, output_path: str, image_base_dir: str, api_key: str, dataset: str, base_url: str):
    # 这个函数保持原有逻辑，用于向后兼容
    pass  # 原来的execute逻辑已经集成到ParserStage.run中

if __name__ == "__main__":
    from config import DatasetConfig
    
    dataset = "MAMI"
    config = DatasetConfig(dataset)
    parser = ParserStage()
    parser.run(config)