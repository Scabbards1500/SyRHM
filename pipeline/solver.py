import re

from config import Config
from utils.clean_data import clean_input, clean_json_string, safe_json_parse
from utils.modle_caller import OpenAIVLModelCaller, QwenVLModelCaller
import base64
import json
import os
from prompts.solver.FHM_solver_prompt import solver_prompt as FHM_prompt
from prompts.solver.HarM_solver_prompt import solver_prompt as HarM_prompt
from prompts.solver.MAMI_solver_prompt import solver_prompt as MAMI_prompt


def extract_label_from_text(text):
    try:
        # 尝试提取label数组
        label_match = re.search(r'"label":\s*\[([^\]]+)\]', text)
        if label_match:
            label_str = label_match.group(1)
            # 解析label数组
            label_parts = re.findall(r'\d+', label_str)
            if label_parts:
                return [int(x) for x in label_parts]
        
        # 尝试提取单个label
        label_match = re.search(r'"label":\s*(\d+)', text)
        if label_match:
            return [int(label_match.group(1))]
        
        # 如果没有找到label，返回默认的5维数组
        return [0, 0, 0, 0, 0]
    except Exception as e:
        print(f"提取label失败: {e}")
        return [0, 0, 0, 0, 0]

class SolverStage:

    def __init__(self, use_openai=False, use_vlm=False):
        self.use_openai = use_openai
        self.use_vlm = use_vlm
        if self.use_openai:
            self.model_caller = OpenAIVLModelCaller()
        else:
            self.model_caller = QwenVLModelCaller()
    
    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    
    def get_solver_prompt(self, dataset_name: str):
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM":
            return HarM_prompt
        elif dataset_name == "MAMI":
            return MAMI_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def _build_solver_input_text(self, input_data: dict) -> str:
        # 基于新的 Planner/Translator 输出构建输入文本
        return f"""
        New Input (Canonical):
        - SymbolicDefinition:
        {json.dumps(input_data.get("Symbolic Definition", []), indent=2, ensure_ascii=False)}
        
        - TranslatedPremise:
        {json.dumps(input_data.get("Translated Premise", {}), indent=2, ensure_ascii=False)}
        
        - TranslatedStatement:
        {json.dumps(input_data.get("Translated Statement", {}), indent=2, ensure_ascii=False)}
        
        - StepByStepPlan:
        {json.dumps(input_data.get("Step by Step Plan", []), indent=2, ensure_ascii=False)}
        
        Instructions:
        Your task is to carry out a logical analysis based on the StepByStepPlan.
        
        Requirements:
        1. **Do not repeat the plan**. Each step in your solution must apply reasoning grounded in the symbolic definitions and the translated premise.
        2. In each step, refer to **specific parts of the translated statement and premise**, and reason using formal logic operators (e.g., ∧, ∨, →, ∀, ∃, ¬).
        3. Identify whether the conditions defined in the premise are satisfied by the image’s description (e.g., whether a stereotype or objectification occurs).
        4. When referencing symbolic terms (e.g., “dishwasher”, “touching chest”), map them to higher-level social constructs (e.g., stereotype, sexual objectification) based on the definitions.
        5. After the steps, return a **MAMI-style label**: a 5-dimensional binary vector, where each dimension corresponds to [Shaming, Stereotype, Objectification, Violence, Misogyny].
        The five-dimensional label:[dim0,dim1,dim2,dim3,dim4]
        **Misogynous (label_dim0=1): If FOL inference shows meme constitutes misogynous content with any of:
            - Shaming (label_dim1=1): humiliates/mocks/degrades women
            - Stereotype (label_dim2=1): reinforces negative stereotypes about women  
            - Objectification (label_dim3=1): treats women as objects
            - Violence (label_dim4=1): depicts/threatens violence against women
        **Not Misogynous (label_dim0=0): All dimensions are 0 [0,0,0,0,0]
        
        Return ONLY valid JSON with fields exactly:
        {{
          "solution": ["Step 1: ...", "Step 2: ..."],
          "label": [0,0,0,0,0]
        }}
"""

    def call_meme_harmful_solver(self, meme_input, solver_prompt,
                                 base64_img: str,
                                 temperature: float = 0.2,
                                 max_tokens: int = 4096) -> dict:
        input_data = meme_input
        image_url = f"data:image/png;base64,{base64_img}"
        
        prompt = solver_prompt + "\n" + self._build_solver_input_text(input_data)

        user_content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": image_url}},
        ]

        try:
            result = self.model_caller.call_model(
                system_prompt="You are an API. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if self.use_openai else None,
            )
            
            # 处理不同的返回格式
            if hasattr(result, 'choices'):
                raw_text = result.choices[0].message.content
            elif isinstance(result, dict) and 'choices' in result:
                raw_text = result['choices'][0]['message']['content']
            else:
                # 如果返回格式不同，尝试直接使用
                raw_text = str(result)
                
        except Exception as e:
            print(f"Model call error: {e}")
            return {
                "reasoning": "Failed to call model",
                "label": [0, 0, 0, 0, 0],
                "confidence": 0.0,
                "solution": []
            }

        # print(f"GPT Raw Response: {repr(raw_text)}")  # 调试信息
        try:
            # 首先尝试直接解析
            raw_text = raw_text.replace("”", "\"").replace("“", "\"").replace("'", "'")
            
            # 尝试解析标准JSON
            try:
                result = json.loads(raw_text)
            except json.JSONDecodeError:
                # 如果标准JSON解析失败，尝试解析Python字典格式
                try:
                    # 将Python字典格式转换为标准JSON格式
                    import ast
                    result = ast.literal_eval(raw_text)
                except (ValueError, SyntaxError):
                    # 如果都失败，尝试安全解析
                    result = safe_json_parse(raw_text, None)
                    if not result:
                        raise json.JSONDecodeError("Failed to parse both JSON and Python dict", raw_text, 0)
            
            # 确保label格式正确
            if isinstance(result, dict) and 'label' in result:
                label = result['label']
                if not isinstance(label, list):
                    # 如果label不是数组，尝试转换
                    if isinstance(label, int):
                        result['label'] = [label]
                    elif isinstance(label, str):
                        # 尝试从字符串中提取数字
                        import re
                        numbers = re.findall(r'\d+', label)
                        if numbers:
                            result['label'] = [int(x) for x in numbers]
                        else:
                            result['label'] = [0, 0, 0, 0, 0]
                    else:
                        result['label'] = [0, 0, 0, 0, 0]
            else:
                result['label'] = [0, 0, 0, 0, 0]
            
            # 兼容 solution 字段
            if 'solution' not in result and 'symbolic_solution' in result:
                result['solution'] = result.get('symbolic_solution', [])
            if 'solution' not in result or not isinstance(result['solution'], list):
                result['solution'] = []
            
            return result
            
        except Exception as e:
            print(f"Failed to parse output: {e}")
            print(f"Raw text: {raw_text}")

            # 尝试使用安全解析
            try:
                result = safe_json_parse(raw_text, None)
                if result:
                    print("使用安全解析成功")
                    # 确保label格式正确
                    if isinstance(result, dict) and 'label' in result:
                        label = result['label']
                        if not isinstance(label, list):
                            if isinstance(label, int):
                                result['label'] = [label]
                            else:
                                result['label'] = ["n", 0, 0, 0, 0]
                    else:
                        result['label'] = ["n", 0, 0, 0, 0]
                    if 'solution' not in result and 'symbolic_solution' in result:
                        result['solution'] = result.get('symbolic_solution', [])
                    if 'solution' not in result or not isinstance(result['solution'], list):
                        result['solution'] = []
                    return result
            except Exception as e2:
                print(f"安全解析也失败: {e2}")

            # 尝试提取label信息
            try:
                label = extract_label_from_text(raw_text)
                if label:
                    print(f"从文本中提取到label: {label}")
                    return {
                        "reasoning": "Failed to parse response, but extracted label from text",
                        "label": label if isinstance(label, list) else [label],
                        "confidence": 0.0,
                        "solution": ["JSON解析失败，但提取到label信息"]
                    }
            except Exception as e3:
                print(f"提取label失败: {e3}")

            # 返回一个默认结果避免程序崩溃
            return {
                "reasoning": "Failed to parse response",
                "label": [0, 0, 0, 0, 0],
                "confidence": 0.0,
                "solution": []
            }

    def call_meme_harmful_solver_vlm(self, meme_input, solver_prompt,
                                     base64_img: str,
                                     temperature: float = 0.2,
                                     max_tokens: int = 4096) -> dict:
        """
        VLM版本的meme有害性判断，允许模型直接参考图片做出最终判断
        保持与LLM版本相同的输入输出格式
        """
        input_data = meme_input
        image_url = f"data:image/png;base64,{base64_img}"
        
        # VLM版本的提示词，传入新的结构，并强调需要参考图片
        vlm_prompt = solver_prompt + "\n" + self._build_solver_input_text(input_data) + "\nNote: You now have direct access to the image. Please examine the image content and use it to enhance your analysis while following the StepByStepPlan."

        user_content = [
            {"type": "text", "text": vlm_prompt},
            {"type": "image_url", "image_url": {"url": image_url}},
        ]

        try:
            result = self.model_caller.call_model(
                system_prompt="You are an API. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if self.use_openai else None,
            )
            
            # 处理不同的返回格式
            if hasattr(result, 'choices'):
                raw_text = result.choices[0].message.content
            elif isinstance(result, dict) and 'choices' in result:
                raw_text = result['choices'][0]['message']['content']
            else:
                # 如果返回格式不同，尝试直接使用
                raw_text = str(result)
                
        except Exception as e:
            print(f"VLM Model call error: {e}")
            return {
                "reasoning": "Failed to call VLM model",
                "label": [0, 0, 0, 0, 0],
                "confidence": 0.0,
                "solution": []
            }

        try:
            # 首先尝试直接解析
            raw_text = raw_text.replace("”", "\"").replace("“", "\"").replace("'", "'")
            
            # 尝试解析标准JSON
            try:
                result = json.loads(raw_text)
            except json.JSONDecodeError:
                # 如果标准JSON解析失败，尝试解析Python字典格式
                try:
                    # 将Python字典格式转换为标准JSON格式
                    import ast
                    result = ast.literal_eval(raw_text)
                except (ValueError, SyntaxError):
                    # 如果都失败，尝试安全解析
                    result = safe_json_parse(raw_text, None)
                    if not result:
                        raise json.JSONDecodeError("Failed to parse both JSON and Python dict", raw_text, 0)
            
            # 确保label格式正确
            if isinstance(result, dict) and 'label' in result:
                label = result['label']
                if not isinstance(label, list):
                    # 如果label不是数组，尝试转换
                    if isinstance(label, int):
                        result['label'] = [label]
                    elif isinstance(label, str):
                        # 尝试从字符串中提取数字
                        import re
                        numbers = re.findall(r'\d+', label)
                        if numbers:
                            result['label'] = [int(x) for x in numbers]
                        else:
                            result['label'] = [0, 0, 0, 0, 0]
                    else:
                        result['label'] = [0, 0, 0, 0, 0]
            else:
                result['label'] = [0, 0, 0, 0, 0]
            
            # 兼容 solution 字段
            if 'solution' not in result and 'symbolic_solution' in result:
                result['solution'] = result.get('symbolic_solution', [])
            if 'solution' not in result or not isinstance(result['solution'], list):
                result['solution'] = []
            
            return result
            
        except Exception as e:
            print(f"Failed to parse VLM output: {e}")
            print(f"Raw text: {raw_text}")

            # 尝试使用安全解析
            try:
                result = safe_json_parse(raw_text, None)
                if result:
                    print("使用安全解析成功")
                    # 确保label格式正确
                    if isinstance(result, dict) and 'label' in result:
                        label = result['label']
                        if not isinstance(label, list):
                            if isinstance(label, int):
                                result['label'] = [label]
                            else:
                                result['label'] = [0, 0, 0, 0, 0]
                    else:
                        result['label'] = [0, 0, 0, 0, 0]
                    if 'solution' not in result and 'symbolic_solution' in result:
                        result['solution'] = result.get('symbolic_solution', [])
                    if 'solution' not in result or not isinstance(result['solution'], list):
                        result['solution'] = []
                    return result
            except Exception as e2:
                print(f"安全解析也失败: {e2}")

            # 尝试提取label信息
            try:
                label = extract_label_from_text(raw_text)
                if label:
                    print(f"从VLM文本中提取到label: {label}")
                    return {
                        "reasoning": "Failed to parse VLM response, but extracted label from text",
                        "label": label if isinstance(label, list) else [label],
                        "confidence": 0.0,
                        "solution": ["VLM JSON解析失败，但提取到label信息"]
                    }
            except Exception as e3:
                print(f"提取VLM label失败: {e3}")

            # 返回一个默认结果避免程序崩溃
            return {
                "reasoning": "Failed to parse VLM response",
                "label": [0, 0, 0, 0, 0],
                "confidence": 0.0,
                "solution": []
            }

    def call_meme_harmful_solver_with_retry(self, meme_input, solver_prompt, base64_img, 
                                           temperature: float = 0.2, max_tokens: int = 4096, 
                                           max_retries: int = 3) -> dict:
        """带重试机制的meme有害性判断"""
        for attempt in range(max_retries):
            try:
                if self.use_vlm:
                    return self.call_meme_harmful_solver_vlm(meme_input, solver_prompt, base64_img, temperature, max_tokens)
                else:
                    return self.call_meme_harmful_solver(meme_input, solver_prompt, base64_img, temperature, max_tokens)
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    # 最后一次尝试失败，返回默认结果
                    return {
                        "reasoning": f"All {max_retries} attempts failed: {str(e)}",
                        "label": [0, 0, 0, 0, 0],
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
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
        print(f"Mode: {'VLM' if self.use_vlm else 'LLM'}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.solved_output), exist_ok=True)

        # 获取对应的 solver prompt
        solver_prompt = self.get_solver_prompt(dataset_config.dataset_name)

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

            img_filename = os.path.basename(item["image"] if dataset_config.dataset_name == "HarM" else item["img"])
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            if not os.path.exists(img_path):
                print(f"Missing image: {img_path}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']}) - {'VLM' if self.use_vlm else 'LLM'} mode")
            base64_img = self.encode_image_to_base64(img_path)
            
            # 根据模式选择不同的调用方法，使用重试机制
            result = self.call_meme_harmful_solver_with_retry(item, solver_prompt, base64_img)
            
            # 构建最终输出
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "label": result.get("label", [0,0,0,0,0]),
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
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    solver = SolverStage(use_openai=args.use_openai, use_vlm=args.use_vlm)
    solver.run(config)