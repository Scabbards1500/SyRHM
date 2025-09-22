import json
import os
from typing import Dict, List, Union, Optional
import requests
import openai
from config import Config

from vllm import LLM, SamplingParams
from vllm.sampling_params import GuidedDecodingParams

"""=====================================OPENAI API===================================="""


class OpenAIVLModelCaller:
    """适用于 GPT-4o 等新模型的 OpenAI vision annd language 模型调用类"""

    def __init__(self):
        if not Config.OPENAI_VL_API_KEY:
            raise ValueError("OPENAI_VL_API_KEY not set.")
        self.client = openai.OpenAI(api_key=Config.OPENAI_VL_API_KEY)
        self.model = Config.OPENAI_VL_MODEL

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]],
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        create_params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if response_format:
            create_params["response_format"] = response_format

        response_content = ""
        try:
            response = self.client.chat.completions.create(**create_params)

            # 检查响应内容是否为空
            if not response.choices or not response.choices[0].message or not response.choices[0].message.content:
                raise Exception("OpenAI API returned empty response content")

            response_content = response.choices[0].message.content.strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            return json.loads(response_content)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"OpenAI API request failed: {str(e)}")


class OpenAILLMModelCaller:
    """通用的 OpenAI LLM 模型调用类"""

    def __init__(self):
        if not Config.OPENAI_LLM_API_KEY:
            raise ValueError("OPENAI_LLM_API_KEY not set.")
        self.client = openai.OpenAI(api_key=Config.OPENAI_LLM_API_KEY)
        self.model = Config.OPENAI_LLM_MODEL

    def call_model(self, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        create_params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if response_format:
            create_params["response_format"] = response_format

        response_content = ""
        try:
            response = self.client.chat.completions.create(**create_params)

            # 检查响应内容是否为空
            if not response.choices or not response.choices[0].message or not response.choices[0].message.content:
                raise Exception("OpenAI API returned empty response content")

            response_content = response.choices[0].message.content.strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            return json.loads(response_content)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"OpenAI API request failed: {str(e)}")


"""=====================================QWEN API===================================="""

import base64
class QwenVLModelCaller:
    """通用的 Qwen vision and language 模型调用类"""

    def __init__(self):
        self.api_key = Config.QWEN_VL_API_KEY
        self.base_url = Config.QWEN_VL_BASE_URL
        self.model = Config.QWEN_VL_MODEL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def _get_image_media_type(self, image_path: str) -> str:
        """根据文件扩展名获取media type"""
        ext = image_path.lower().split('.')[-1]
        if ext in ['jpg', 'jpeg']:
            return "image/jpeg"
        elif ext == 'png':
            return "image/png"
        elif ext == 'gif':
            return "image/gif"
        elif ext == 'webp':
            return "image/webp"
        else:
            return "image/jpeg"  # 默认

    def _encode_image(self, image_path: str) -> str:
        """将图片编码为base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def _prepare_messages(self, system_prompt: str, user_content: Union[str, List[Dict]],
                          system_content_type: str = "text") -> List[Dict]:

        processed_user_content = []
        if isinstance(user_content, list):
            for item in user_content:
                if item.get("type") == "image":
                    # 处理本地图片文件
                    image_path = item["image"]
                    if os.path.exists(image_path):
                        base64_image = self._encode_image(image_path)
                        media_type = self._get_image_media_type(image_path)
                        processed_user_content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{base64_image}"
                            }
                        })
                    else:
                        # 如果文件不存在，可以跳过或记录错误
                        print(f"Warning: Image file not found at {image_path}, skipping.")
                elif item.get("type") == "image_url":
                    # 支持已经是URL格式的图片
                    processed_user_content.append(item)
                else:
                    # 处理文本等其他类型
                    processed_user_content.append(item)
        elif isinstance(user_content, str):
            processed_user_content.append({"type": "text", "text": user_content})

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
                "content": processed_user_content
            }
        ]
        return messages

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]], system_content_type: str = "text",
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:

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

        response_content = ""
        try:
            response = requests.post(self.base_url, headers=self.headers, json=data)
            print(f"raw_text:{response}")
            response.raise_for_status()
            result = response.json()

            # 检查响应内容是否为空
            if not result.get("choices") or not result["choices"][0].get("message") or not result["choices"][0][
                "message"].get("content"):
                raise Exception("API returned empty response content")

            response_content = result["choices"][0]["message"]["content"].strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            return json.loads(response_content)
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")


class QwenLLMModelCaller:
    """通用的 Qwen LLM 模型调用类"""

    def __init__(self):
        self.api_key = Config.QWEN_LLM_API_KEY
        self.base_url = Config.QWEN_LLM_BASE_URL
        self.model = Config.QWEN_LLM_MODEL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def _prepare_messages(self, system_prompt: str, user_content: str) -> List[Dict]:
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

    def call_model(self, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None, **kwargs) -> Dict:
        messages = self._prepare_messages(system_prompt, user_content)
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

        response_content = ""
        try:
            response = requests.post(self.base_url, headers=self.headers, json=data)
            print(f"raw_text:{response}")
            response.raise_for_status()
            result = response.json()

            # 检查响应内容是否为空
            if not result.get("choices") or not result["choices"][0].get("message") or not result["choices"][0]["message"].get("content"):
                raise Exception("API returned empty response content")

            response_content = result["choices"][0]["message"]["content"].strip()
            if response_content.startswith("```json\n"):
                response_content = response_content[7:-3].strip()
            return json.loads(response_content)
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")


"""=====================================CLAUDE API===================================="""


class ClaudeVLModelCaller:
    """Claude vision and language 模型调用类"""

    def __init__(self):
        if not Config.CLAUDE_VL_API_KEY:
            raise ValueError("CLAUDE_VL_API_KEY not set.")
        self.api_key = Config.CLAUDE_VL_API_KEY
        self.model = Config.CLAUDE_VL_MODEL
        self.headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }

    def _prepare_messages(self, system_prompt: str, user_content: Union[str, List[Dict]]) -> Dict:
        """准备Claude API的消息格式"""
        if isinstance(user_content, str):
            # 纯文本模式
            return {
                "model": self.model,
                "max_tokens": 4096,
                "system": system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": user_content
                    }
                ]
            }
        elif isinstance(user_content, list):
            # 多模态模式
            content = []
            for item in user_content:
                if item["type"] == "text":
                    content.append({
                        "type": "text",
                        "text": item["text"]
                    })
                elif item["type"] == "image":
                    # 处理图片路径
                    import base64
                    with open(item["image"], "rb") as image_file:
                        image_data = base64.b64encode(image_file.read()).decode("utf-8")
                    content.append({
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": image_data
                        }
                    })
                elif item["type"] == "image_url":
                    # 处理base64图片URL
                    image_url = item["image_url"]["url"]
                    if image_url.startswith("data:image"):
                        # 提取base64数据
                        header, data = image_url.split(",", 1)
                        media_type = header.split(":")[1].split(";")[0]
                        content.append({
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": data
                            }
                        })

            return {
                "model": self.model,
                "max_tokens": 4096,
                "system": system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            }
        else:
            raise ValueError("user_content must be str or list of multimodal dicts")

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]],
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        """调用Claude VL模型"""
        data = self._prepare_messages(system_prompt, user_content)
        data["max_tokens"] = max_tokens
        data["temperature"] = temperature

        response_content = ""
        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=self.headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()

            # 检查响应内容是否为空
            if not result.get("content") or not result["content"][0].get("text"):
                raise Exception("Claude API returned empty response content")

            response_content = result["content"][0]["text"].strip()

            # 处理JSON响应格式
            if response_format and response_format.get("type") == "json_object":
                try:
                    # 尝试提取JSON部分
                    json_start = response_content.find('{')
                    json_end = response_content.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_content[json_start:json_end]
                        return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

            # 如果不是JSON格式或解析失败，返回原始文本
            return {"content": response_content}

        except requests.exceptions.RequestException as e:
            raise Exception(f"Claude API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")
"""======================================Intern_VL==========================="""


class InternVLModelCaller:
    """通用的 Intern Vision and Language 模型调用类"""

    def __init__(self):
        self.api_key = Config.Intern_VL_API_KEY
        self.base_url = Config.Intern_VL_BASE_URL
        self.model = Config.Intern_VL_MODEL

        if not self.model:
            raise ValueError("Intern_VL_MODEL environment variable not set")

        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def _get_image_media_type(self, image_path: str) -> str:
        """根据文件扩展名获取media type"""
        ext = image_path.lower().split('.')[-1]
        if ext in ['jpg', 'jpeg']:
            return "image/jpeg"
        elif ext == 'png':
            return "image/png"
        elif ext == 'gif':
            return "image/gif"
        elif ext == 'webp':
            return "image/webp"
        else:
            return "image/jpeg"  # 默认

    def _encode_image(self, image_path: str) -> str:
        """将图片编码为base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def _prepare_messages(self, system_prompt: str, user_content: Union[str, List[Dict]]) -> List[Dict]:
        """准备Intern VL API所需的messages格式"""
        processed_user_content = []
        if isinstance(user_content, list):
            for item in user_content:
                if item.get("type") == "text":
                    processed_user_content.append({
                        "type": "text",
                        "text": item["text"]
                    })
                elif item.get("type") == "image":
                    # 处理本地图片文件
                    image_path = item["image"]
                    if os.path.exists(image_path):
                        base64_image = self._encode_image(image_path)
                        media_type = self._get_image_media_type(image_path)
                        processed_user_content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{base64_image}"
                            }
                        })
                    else:
                        print(f"Warning: Image file not found at {image_path}, skipping.")
        elif isinstance(user_content, str):
            processed_user_content.append({"type": "text", "text": user_content})

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": processed_user_content}
        ]
        return messages

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]],
                   temperature: float = 0.7, max_tokens: int = 1024,
                   response_format: Optional[Dict] = None, **kwargs) -> Dict:
        """调用Intern VL API并返回结果"""

        messages = self._prepare_messages(system_prompt, user_content)

        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        # 添加可选参数
        for key, value in kwargs.items():
            if key in ["top_p", "stream", "stop", "presence_penalty", "frequency_penalty"]:
                data[key] = value

        # 如果需要JSON格式的响应
        if response_format:
            data["response_format"] = response_format

        try:
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=data,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()

            # 提取响应内容
            if not result.get("choices") or not result["choices"][0].get("message") or not result["choices"][0][
                "message"].get("content"):
                raise Exception("Intern_VL API returned empty response content")

            response_content = result["choices"][0]["message"]["content"].strip()

            # 如果请求的是JSON格式响应，尝试解析JSON
            if response_format and response_format.get("type") == "json_object":
                try:
                    if response_content.startswith("```json"):
                        # 移除可能存在的Markdown JSON代码块格式
                        response_content = response_content.split("```json", 1)[1]
                        if "```" in response_content:
                            response_content = response_content.split("```", 1)[0]
                        response_content = response_content.strip()

                    return json.loads(response_content)
                except json.JSONDecodeError as e:
                    print(f"Warning: Failed to parse response as JSON: {e}. Raw content: '{response_content}'")
                    # 如果解析失败，返回原始响应
                    return {"raw_response": response_content}
            else:
                # 非JSON响应直接返回
                return {"response": response_content}

        except requests.exceptions.RequestException as e:
            raise Exception(f"Claude API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")


class ClaudeLLMModelCaller:
    """Claude LLM 模型调用类"""

    def __init__(self):
        if not Config.CLAUDE_LLM_API_KEY:
            raise ValueError("CLAUDE_LLM_API_KEY not set.")
        self.api_key = Config.CLAUDE_LLM_API_KEY
        self.model = Config.CLAUDE_LLM_MODEL
        self.headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }

    def call_model(self, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        """调用Claude LLM模型"""
        data = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": user_content
                }
            ]
        }

        response_content = ""
        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=self.headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()

            # 检查响应内容是否为空
            if not result.get("content") or not result["content"][0].get("text"):
                raise Exception("Claude API returned empty response content")

            response_content = result["content"][0]["text"].strip()

            # 处理JSON响应格式
            if response_format and response_format.get("type") == "json_object":
                try:
                    # 尝试提取JSON部分
                    json_start = response_content.find('{')
                    json_end = response_content.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_content[json_start:json_end]
                        return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

            # 如果不是JSON格式或解析失败，返回原始文本
            return json.loads(response_content)

        except requests.exceptions.RequestException as e:
            raise Exception(f"Claude API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse response as JSON: {str(e)}. Raw content: '{response_content}'")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")


"""=====================================LOCAL MODEL===================================="""
import torch
import json
from typing import Union, List, Dict, Optional
from transformers import AutoTokenizer, AutoModel, AutoProcessor, GenerationConfig, AutoModelForCausalLM, AutoConfig, \
    StoppingCriteria, StoppingCriteriaList
from qwen_vl_utils import process_vision_info  # 你需要确保这个模块存在


class StopOnEndStr(StoppingCriteria):
    def __init__(self, tokenizer, stop_str="END"):
        super().__init__()
        self.tokenizer = tokenizer
        self.stop_str = stop_str
        self.stop_token_ids = tokenizer(stop_str, add_special_tokens=False).input_ids

    def __call__(self, input_ids, scores, **kwargs):
        # 检查当前生成的token序列的末尾是否出现了停止字符串对应的token序列
        if len(input_ids[0]) < len(self.stop_token_ids):
            return False
        if input_ids[0][-len(self.stop_token_ids):].tolist() == self.stop_token_ids:
            return True
        return False


"""============== normal ============"""
# 图文多模态模式
from PIL import Image
import torchvision.transforms as T
from torchvision.transforms.functional import InterpolationMode


def dynamic_preprocess(image, min_num=1, max_num=12, image_size=448, use_thumbnail=False):
    """动态预处理图像"""
    orig_width, orig_height = image.size
    aspect_ratio = orig_width / orig_height

    # 计算目标比例
    target_ratios = set(
        (i, j) for n in range(min_num, max_num + 1)
        for i in range(1, n + 1)
        for j in range(1, n + 1)
        if i * j <= max_num and i * j >= min_num
    )
    target_ratios = sorted(target_ratios, key=lambda x: x[0] * x[1])

    # 找到最接近的宽高比
    target_aspect_ratio = find_closest_aspect_ratio(
        aspect_ratio, target_ratios, orig_width, orig_height, image_size
    )

    # 计算目标宽度和高度
    target_width = image_size * target_aspect_ratio[0]
    target_height = image_size * target_aspect_ratio[1]
    blocks = target_aspect_ratio[0] * target_aspect_ratio[1]

    # 调整图像大小
    resized_img = image.resize((target_width, target_height))
    processed_images = []

    # 分割图像
    for i in range(blocks):
        box = (
            (i % (target_width // image_size)) * image_size,
            (i // (target_width // image_size)) * image_size,
            ((i % (target_width // image_size)) + 1) * image_size,
            ((i // (target_width // image_size)) + 1) * image_size
        )
        split_img = resized_img.crop(box)
        processed_images.append(split_img)

    # 添加缩略图
    if use_thumbnail and len(processed_images) != 1:
        thumbnail_img = image.resize((image_size, image_size))
        processed_images.append(thumbnail_img)

    return processed_images


def find_closest_aspect_ratio(aspect_ratio, target_ratios, width, height, image_size):
    """找到最接近的宽高比"""
    best_ratio_diff = float('inf')
    best_ratio = (1, 1)
    area = width * height

    for ratio in target_ratios:
        target_aspect_ratio = ratio[0] / ratio[1]
        ratio_diff = abs(aspect_ratio - target_aspect_ratio)
        if ratio_diff < best_ratio_diff:
            best_ratio_diff = ratio_diff
            best_ratio = ratio
        elif ratio_diff == best_ratio_diff:
            if area > 0.5 * image_size * image_size * ratio[0] * ratio[1]:
                best_ratio = ratio

    return best_ratio
def load_image(image_file, input_size=448, max_num=12):
    """加载和预处理图像"""
    IMAGENET_MEAN = (0.485, 0.456, 0.406)
    IMAGENET_STD = (0.229, 0.224, 0.225)

    def build_transform(input_size):
        return T.Compose([
            T.Lambda(lambda img: img.convert('RGB') if img.mode != 'RGB' else img),
            T.Resize((input_size, input_size), interpolation=InterpolationMode.BICUBIC),
            T.ToTensor(),
            T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
        ])

    image = Image.open(image_file).convert('RGB')
    transform = build_transform(input_size=input_size)
    images = dynamic_preprocess(image, image_size=input_size, use_thumbnail=True, max_num=max_num)
    pixel_values = [transform(image) for image in images]
    pixel_values = torch.stack(pixel_values)
    return pixel_values


class LocalVLMModelCaller:
    """本地视觉语言模型调用类，兼容 Qwen2.5-VL / LLaVA 等"""

    def __init__(self):

        self.model_path = Config.LOCAL_VLM_PATH
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.tokenizer = None
        self.processor = None
        self._load_model()
        config = AutoConfig.from_pretrained(self.model_path, trust_remote_code=True)
        self.model_type = config.model_type
        print(self.model_type)
    def _load_model(self):
        """自动加载视觉语言模型及其处理器"""
        try:
            print(f"Loading local VLM model from {self.model_path}...")

            config = AutoConfig.from_pretrained(self.model_path, trust_remote_code=True)
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path, trust_remote_code=True)
            self.processor = AutoProcessor.from_pretrained(self.model_path, trust_remote_code=True)

            # 判断模型类型（适配 Qwen2.5-VL / LLaVA）
            if config.model_type.startswith("qwen"):
                from transformers import Qwen2_5_VLForConditionalGeneration
                self.model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
                    self.model_path,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto",
                    trust_remote_code=True
                )
            elif config.model_type.startswith("llava"):  # Added for LLaVA models

                from transformers import LlavaNextForConditionalGeneration,LlavaOnevisionForConditionalGeneration
                # print(f"self.model_type:{config.model_type}")
                if config.model_type == "llava_onevision":

                    self.model = LlavaOnevisionForConditionalGeneration.from_pretrained(
                        self.model_path,
                        torch_dtype=torch.float16,
                        device_map="auto",
                        trust_remote_code=True
                    )
                else:
                    self.model = LlavaNextForConditionalGeneration.from_pretrained(
                        self.model_path,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        device_map="auto",
                        trust_remote_code=True
                    )
            elif config.model_type.startswith("mllama"):
                from transformers import MllamaForConditionalGeneration
                self.model = MllamaForConditionalGeneration.from_pretrained(
                        self.model_path,
                        torch_dtype=torch.bfloat16,
                        device_map="auto",
                    )
            elif config.model_type.startswith("internvl_chat"):
                self.model = AutoModel.from_pretrained(
                    self.model_path,
                    torch_dtype=torch.float16,  # 改为float16而不是bfloat16
                    device_map="auto",
                    trust_remote_code=True
                ).eval()

                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_path,
                    trust_remote_code=True,
                    use_fast=False
                )
            else:
                self.model = AutoModel.from_pretrained(
                    self.model_path,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto" if self.device == "cuda" else None,
                    trust_remote_code=True
                )

            print(f"Local VLM model loaded successfully on {self.device}")
        except Exception as e:
            raise Exception(f"Failed to load local VLM model from {self.model_path}: {str(e)}")

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]],
                   temperature: float = 1.0, max_tokens: int = 1024, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        """调用本地VLM模型，支持文本或图文混合输入"""

        try:
            if isinstance(user_content, str):
                # 文本-only 模式（可用于纯语言模型）
                full_prompt = f"{system_prompt}\n\n{user_content}"

                inputs = self.tokenizer(full_prompt, return_tensors="pt", truncation=True, max_length=2048)
                inputs = inputs.to(self.device)

            elif isinstance(user_content, list):
                # print(f"self.model_type:{self.model_type}")
                if self.model_type == "llava_onevision":
                    # 图文多模态模式
                    from PIL import Image
                    image = None
                    text_parts = []
                    for item in user_content:
                        if item["type"] == "text":
                            text_parts.append(item["text"])
                        elif item["type"] == "image":
                            # 直接加载图片
                            image_path = item["image"]
                            image = Image.open(image_path)

                    messages = [
                        {
                            "role": "user",
                            "content": [{"type": "text", "text": f"{system_prompt}\n{text_parts}"},
                                        {"type": "image"}
                                        ]
                        }
                    ]
                    text = self.processor.apply_chat_template(messages, add_generation_prompt=True)

                    inputs = self.processor(
                        images=image,
                        text=text,
                        return_tensors="pt"
                    )
                    inputs = inputs.to(self.device)
                elif self.model_type == "llava_next":
                    # 图文多模态模式
                    from PIL import Image
                    image = None
                    text_parts = []
                    for item in user_content:
                        if item["type"] == "text":
                            text_parts.append(item["text"])
                        elif item["type"] == "image":
                            # 直接加载图片
                            image_path = item["image"]
                            image = Image.open(image_path)

                    messages = [
                        {
                            "role": "user",
                            "content": [{"type": "text", "text": f"{system_prompt}\n{text_parts}"},
                                        {"type": "image","url":image_path}
                                        ]
                        }
                    ]
                    text = self.processor.apply_chat_template(messages, add_generation_prompt=True)

                    inputs = self.processor(
                        images=image,
                        text=text,
                        return_tensors="pt"
                    )
                elif self.model_type == "mllama":
                    # 图文多模态模式
                    from PIL import Image
                    image = None
                    text_parts = []
                    for item in user_content:
                        if item["type"] == "text":
                            text_parts.append(item["text"])
                        elif item["type"] == "image":
                            # 直接加载图片
                            image_path = item["image"]
                            image = Image.open(image_path)

                    messages = [
                        {
                            "role": "user",
                            "content": [{"type": "text", "text": f"{system_prompt}\n{text_parts}"},
                                        {"type": "image"}
                                        ]
                        }
                    ]
                    text = self.processor.apply_chat_template(messages, add_generation_prompt=True)

                    inputs = self.processor(
                        images=image,
                        text=text,
                        return_tensors="pt"
                    )
                    inputs = inputs.to(self.device)
                elif self.model_type == "internvl_chat":
                    # 图文多模态模式
                    from PIL import Image
                    import torchvision.transforms as T
                    from torchvision.transforms.functional import InterpolationMode

                    image = None
                    text_parts = []
                    for item in user_content:
                        if item["type"] == "text":
                            text_parts.append(item["text"])
                        elif item["type"] == "image":
                            # 直接加载图片
                            image_path = item["image"]
                            image = Image.open(image_path).convert('RGB')

                    # 将text_parts列表合并为单个字符串
                    text = " ".join(text_parts)

                    # 如果有图像，添加<image>标记
                    if image is not None:
                        question = '<image>\n' + text
                    else:
                        question = text

                    # 处理图像
                    input_size = 448  # InternVL3.5的默认输入大小
                    pixel_values = load_image(image_path, input_size=input_size, max_num=12)
                    pixel_values = pixel_values.to(torch.float16).to(self.device)  # 改为float16

                    # 生成配置
                    generation_config = {
                        'max_new_tokens': max_tokens,
                        'temperature': temperature,
                        'do_sample': temperature > 0
                    }

                    # 调用模型进行对话
                    with torch.no_grad():
                        response = self.model.chat(
                            self.tokenizer,
                            pixel_values,
                            question,
                            generation_config
                        )
                    print(response)
                    return {"content": response.strip()}
                else:

                    # 图文多模态模式
                    messages = [
                        {
                            "role": "system",
                            "content": [{"type": "text", "text": system_prompt}]
                        },
                        {
                            "role": "user",
                            "content": user_content
                        }
                    ]
                    print(f"messages: {messages}")
                    text = self.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

                    image_inputs, video_inputs = process_vision_info(messages)

                    inputs = self.processor(
                        text=[text],
                        images=image_inputs,
                        videos=video_inputs,
                        padding=True,
                        return_tensors="pt"
                    )
                    inputs = inputs.to(self.device)
            else:
                raise ValueError("user_content must be str or list of multimodal dicts")

            # 推理生成
            generation_config = GenerationConfig(
                max_new_tokens=max_tokens,
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                **kwargs
            )

            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    # max_new_tokens=max_tokens,
                    generation_config=generation_config
                )

            # 解码文本（跳过 prompt 部分）
            if hasattr(inputs, "input_ids"):
                generated_ids_trimmed = [
                    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, outputs)
                ]
            else:
                generated_ids_trimmed = outputs

            output_text = self.processor.batch_decode(
                generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
            )[0]
            # output_text = self.processor.decode(outputs[0][2:], skip_special_tokens=True)
            print(output_text)
            if response_format and response_format.get("type") == "json_object":
                try:
                    json_start = output_text.find('{')
                    json_end = output_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = output_text[json_start:json_end]
                        print(json_str)
                        return json.loads(json_str)
                except json.JSONDecodeError as e :
                    print("❌ 解析失败:", str(e))

            return {"content": output_text.strip()}

        except Exception as e:
            raise Exception(f"Local VLM model call failed: {str(e)}")


class LocalLLMModelCaller:
    """本地大语言模型调用类"""

    def __init__(self):
        self.model_path = Config.LOCAL_LLM_PATH
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()

    def _load_model(self):
        """加载本地模型"""
        try:
            print(f"Loading local LLM model from {self.model_path}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path, trust_remote_code=True)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True
            )

            if self.device == "cpu":
                self.model = self.model.to(self.device)

            print(f"Local LLM model loaded successfully on {self.device}")
        except Exception as e:
            raise Exception(f"Failed to load local LLM model from {self.model_path}: {str(e)}")

    def call_model(self, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        """调用本地LLM模型"""
        try:
            # 构建完整提示词
            full_prompt = f"{system_prompt}\n\n{user_content}"

            # 编码输入
            inputs = self.tokenizer(full_prompt, return_tensors="pt", truncation=True, max_length=2048)
            inputs = inputs.to(self.device)

            stopping_criteria = StoppingCriteriaList([StopOnEndStr(self.tokenizer, stop_str="END")])

            # 生成配置
            generation_config = GenerationConfig(
                max_new_tokens=max_tokens,
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                **kwargs
            )

            # 生成回复
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    generation_config=generation_config,
                    stopping_criteria=stopping_criteria
                )

            # 解码输出
            response_text = self.tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)

            # 尝试解析JSON响应
            try:
                if response_format and response_format.get("type") == "json_object":
                    # 尝试提取JSON部分
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_text[json_start:json_end]
                        return json.loads(json_str)
                    else:
                        # 如果没有找到JSON，返回原始文本
                        return {"content": response_text.strip()}
                else:
                    return {"content": response_text.strip()}
            except json.JSONDecodeError:
                return {"content": response_text.strip()}

        except Exception as e:
            raise Exception(f"Local LLM model call failed: {str(e)}")


"""============== vllm ============"""


class LocalLLMModelCaller_VLLM:
    """本地大语言模型调用类"""

    def __init__(self):
        self.model_path = Config.LOCAL_LLM_PATH
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()

    def _load_model(self):
        """加载本地模型"""
        os.environ["CUDA_VISIBLE_DEVICES"] = "0,1"
        try:
            print(f"Loading local LLM model from {self.model_path}...")
            self.model = LLM(model=self.model_path,
                             trust_remote_code=True,
                             gpu_memory_utilization=0.7,
                             max_model_len=4096,
                             tensor_parallel_size=2)
            # self.device = "cuda"
            print(f"Local LLM model loaded successfully on {self.device}")
        except Exception as e:
            raise Exception(f"Failed to load local LLM model from {self.model_path}: {str(e)}")

    def call_model(self, schema, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 5200, response_format: Optional[Dict] = None,
                   **kwargs) -> Dict:
        """调用本地LLM模型"""
        try:
            full_prompt = f"{system_prompt}\n\n{user_content}"
            guided = GuidedDecodingParams(json=schema)
            sampling = SamplingParams(
                temperature=temperature,
                max_tokens=max_tokens,
                guided_decoding=guided
            )
            outputs = self.model.generate(
                prompts=full_prompt,
                sampling_params=sampling
            )
            print(outputs[0].outputs[0].text)
            return outputs[0].outputs[0].text
        except Exception as e:
            raise Exception(f"Local LLM model call failed: {str(e)}")
