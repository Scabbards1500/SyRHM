import json
from typing import Dict, List, Union, Optional
import requests
import openai
from config import Config


class OpenAIVLModelCaller:
    """适用于 GPT-4o 等新模型的 OpenAI vision annd language 模型调用类"""

    def __init__(self):
        if not Config.OPENAI_VL_API_KEY:
            raise ValueError("OPENAI_VL_API_KEY not set.")
        self.client = openai.OpenAI(api_key=Config.OPENAI_VL_API_KEY)
        self.model = Config.OPENAI_VL_MODEL

    def call_model(self, system_prompt: str, user_content: Union[str, List[Dict]],
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None, **kwargs) -> Dict:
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
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None, **kwargs) -> Dict:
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

        response_content = ""
        try:
            response = requests.post(self.base_url, headers=self.headers, json=data)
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


