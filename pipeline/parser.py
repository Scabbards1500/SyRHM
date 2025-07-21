import os
import json
import base64
import requests
import argparse
import csv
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
    
    def _prepare_messages(self, 
                         system_prompt: str,
                         user_content: Union[str, List[Dict]],
                         system_content_type: str = "text") -> List[Dict]:
        """准备模型输入的消息格式
        
        Args:
            system_prompt: 系统提示词
            user_content: 用户输入内容，可以是字符串或多模态内容列表
            system_content_type: 系统提示词的内容类型，默认为text
        """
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

    def call_model(self,
                  system_prompt: str,
                  user_content: Union[str, List[Dict]],
                  system_content_type: str = "text",
                  temperature: float = 1.0,
                  max_tokens: int = 4096,
                  response_format: Optional[Dict] = None,
                  **kwargs) -> Dict:
        """通用的模型调用接口
        
        Args:
            system_prompt: 系统提示词
            user_content: 用户输入内容
            system_content_type: 系统提示词的内容类型
            temperature: 采样温度
            max_tokens: 最大生成长度
            response_format: 响应格式要求
            **kwargs: 其他模型参数
        """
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
            
            # 处理可能的JSON包装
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
    """解析阶段：使用 Qwen 多模态模型解析图片，提取元素和描述"""
    
    def __init__(self):
        self.model_caller = QwenModelCaller(
            api_key=Config.QWEN_API_KEY,
            base_url=Config.QWEN_BASE_URL,
            model=Config.QWEN_MODEL
        )
        self.limit_count = 10  # 可以通过参数调整
    
    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    
    def generate_image_description(self, base64_image: str, img_text: str) -> dict:
        system_prompt = "You are a meme analysis assistant. You need to extract the main visual elements in the image, explain the meaning of the picture, and summarize the theme it conveys. All answers must be JSON, with the fixed fields {elements: list[str], description: str}"
        
        user_content = [
            {
                "type": "text",
                "text": "Please analyze this meme:Elements: all relevant people, objects, features in the image.Description: describe the content of this image"
            },
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{base64_image}"}
            },
            {
                "type": "text",
                "text": img_text
            }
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
            print(f"Failed to generate image description: {e}")
            return {
                "elements": [],
                "description": ""
            }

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
            
            count += 1
            if count >= self.limit_count:
                print(f"Reached limit: processed {count} items")
                break
        
        print(f"Parser stage completed. Results saved to: {dataset_config.parsed_output}")
        print("--- Parser Stage Finished ---\n")

# 保持向后兼容的函数接口
def encode_image_to_base64(image_path: str) -> str:
    return ParserStage().encode_image_to_base64(image_path)

def generate_image_description(base64_image: str, img_text: str, api_key: str, base_url: str) -> dict:
    model_caller = QwenModelCaller(api_key=api_key, base_url=base_url, model=Config.QWEN_MODEL)
    parser = ParserStage()
    parser.model_caller = model_caller
    return parser.generate_image_description(base64_image, img_text)

if __name__ == "__main__":
    from config import DatasetConfig
    
    dataset = "MAMI"
    config = DatasetConfig(dataset)
    parser = ParserStage()
    parser.run(config)