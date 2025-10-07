import json
import os
from typing import Dict, List, Union, Optional
import requests
from config import Config


import base64
"""=====================================QWEN API===================================="""
class QwenVLModelCaller:
    """General Qwen vision and language model calling class"""

    def __init__(self):
        self.api_key = Config.QWEN_VL_API_KEY
        self.base_url = Config.QWEN_VL_BASE_URL
        self.model = Config.QWEN_VL_MODEL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def _get_image_media_type(self, image_path: str) -> str:
        """Get media type based on file extension"""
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
            return "image/jpeg"  # Default

    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def _prepare_messages(self, system_prompt: str, user_content: Union[str, List[Dict]],
                          system_content_type: str = "text") -> List[Dict]:

        processed_user_content = []
        if isinstance(user_content, list):
            for item in user_content:
                if item.get("type") == "image":
                    # Handle local image files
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
                        # If file doesn't exist, skip or log error
                        print(f"Warning: Image file not found at {image_path}, skipping.")
                elif item.get("type") == "image_url":
                    # Support images that are already in URL format
                    processed_user_content.append(item)
                else:
                    # Handle text and other types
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

            # Check if response content is empty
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
    """General Qwen LLM model calling class"""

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

            # Check if response content is empty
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

"""=====================================LOCAL MODEL===================================="""
import torch
import json
from typing import Union, List, Dict, Optional
from transformers import AutoTokenizer, AutoModel, AutoProcessor, GenerationConfig, AutoModelForCausalLM, AutoConfig, StoppingCriteria, StoppingCriteriaList
from qwen_vl_utils import process_vision_info  # You need to ensure this module exists

class StopOnEndStr(StoppingCriteria):
    def __init__(self, tokenizer, stop_str="END"):
        super().__init__()
        self.tokenizer = tokenizer
        self.stop_str = stop_str
        self.stop_token_ids = tokenizer(stop_str, add_special_tokens=False).input_ids

    def __call__(self, input_ids, scores, **kwargs):
        # Check if the stop string corresponding token sequence appears at the end of the current generated token sequence
        if len(input_ids[0]) < len(self.stop_token_ids):
            return False
        if input_ids[0][-len(self.stop_token_ids):].tolist() == self.stop_token_ids:
            return True
        return False

"""============== normal ============"""
class LocalVLMModelCaller:
    """Local vision-language model calling class, compatible with Qwen2.5-VL / LLaVA etc."""

    def __init__(self):
        self.model_path = Config.LOCAL_VLM_PATH
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.tokenizer = None
        self.processor = None
        self._load_model()

    def _load_model(self):
        """Automatically load vision-language model and its processor"""
        try:
            print(f"Loading local VLM model from {self.model_path}...")

            config = AutoConfig.from_pretrained(self.model_path, trust_remote_code=True)
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path, trust_remote_code=True)
            self.processor = AutoProcessor.from_pretrained(self.model_path, trust_remote_code=True)

            # Determine model type (adapt to Qwen2.5-VL / LLaVA)
            if config.model_type.startswith("qwen"):
                from transformers import Qwen2_5_VLForConditionalGeneration
                self.model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
                    self.model_path,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto",
                    trust_remote_code=True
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
                   temperature: float = 1.0, max_tokens: int = 1024, response_format: Optional[Dict] = None, **kwargs) -> Dict:
        """Call local VLM model, supports text or text-image mixed input"""

        try:
            if isinstance(user_content, str):
                # Text-only mode (can be used for pure language models)
                full_prompt = f"{system_prompt}\n\n{user_content}"
                inputs = self.tokenizer(full_prompt, return_tensors="pt", truncation=True, max_length=2048)
                inputs = inputs.to(self.device)

            elif isinstance(user_content, list):
                # Text-image multimodal mode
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

            # Inference generation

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
                    generation_config=generation_config
                )
            # Decode text (skip prompt part)
            if hasattr(inputs, "input_ids"):
                generated_ids_trimmed = [
                    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, outputs)
                ]
            else:
                generated_ids_trimmed = outputs

            # output_text = self.processor.batch_decode(
            #     generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
            # )[0]

            output_text = self.processor.batch_decode(
                generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
            )[0]
            if response_format and response_format.get("type") == "json_object":
                try:
                    json_start = output_text.find('{')
                    json_end = output_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = output_text[json_start:json_end]
                        return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

            return {"content": output_text.strip()}

        except Exception as e:
            raise Exception(f"Local VLM model call failed: {str(e)}")



class LocalLLMModelCaller:
    """Local large language model calling class"""

    def __init__(self):
        self.model_path = Config.LOCAL_LLM_PATH
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()

    def _load_model(self):
        """Load local model"""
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
                   temperature: float = 1.0, max_tokens: int = 4096, response_format: Optional[Dict] = None, **kwargs) -> Dict:
        """Call local LLM model"""
        try:
            # Build complete prompt
            full_prompt = f"{system_prompt}\n\n{user_content}"

            # Encode input
            inputs = self.tokenizer(full_prompt, return_tensors="pt", truncation=True, max_length=2048)
            inputs = inputs.to(self.device)

            stopping_criteria = StoppingCriteriaList([StopOnEndStr(self.tokenizer, stop_str="END")])

            # Generation configuration
            generation_config = GenerationConfig(
                max_new_tokens=max_tokens,
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                **kwargs
            )

            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    generation_config=generation_config,
                    stopping_criteria = stopping_criteria
                )

            # Decode output
            response_text = self.tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)

            # Try to parse JSON response
            try:
                if response_format and response_format.get("type") == "json_object":
                    # Try to extract JSON part
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_text[json_start:json_end]
                        return json.loads(json_str)
                    else:
                        # If no JSON found, return original text
                        return {"content": response_text.strip()}
                else:
                    return {"content": response_text.strip()}
            except json.JSONDecodeError:
                return {"content": response_text.strip()}

        except Exception as e:
            raise Exception(f"Local LLM model call failed: {str(e)}")

"""============== vllm ============"""

from vllm import LLM, SamplingParams
from vllm.sampling_params import GuidedDecodingParams
class LocalLLMModelCaller_VLLM:
    """Local large language model calling class"""

    def __init__(self):
        self.model_path = Config.LOCAL_LLM_PATH
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()

    def _load_model(self):
        """Load local model"""
        os.environ["CUDA_VISIBLE_DEVICES"] = "2,3"
        try:
            print(f"Loading local LLM model from {self.model_path}...")
            self.model = LLM(model=self.model_path,
                        trust_remote_code=True,
                        gpu_memory_utilization=0.7,
                        max_model_len=1024,
                        tensor_parallel_size=2)
            # self.device = "cuda"
            print(f"Local LLM model loaded successfully on {self.device}")
        except Exception as e:
            raise Exception(f"Failed to load local LLM model from {self.model_path}: {str(e)}")

    def call_model(self,schema, system_prompt: str, user_content: str,
                   temperature: float = 1.0, max_tokens: int = 5200, response_format: Optional[Dict] = None, **kwargs) -> Dict:
        """Call local LLM model"""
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
