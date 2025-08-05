import openai
import json
import os
import re
from prompts.solver.FHM_solver_prompt import solver_prompt as FHM_prompt
from prompts.solver.HarM_solver_prompt import solver_prompt as HarM_prompt
from prompts.solver.MAMI_solver_prompt import solver_prompt as MAMI_prompt
from config import Config
from utils.clean_data import clean_input
import base64

def safe_json_parse(json_str, default_result=None):
    if not json_str or not isinstance(json_str, str):
        return default_result

    try:
        # 首先尝试直接解析
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")

        # 尝试修复常见的JSON格式问题
        try:
            # 修复1: 处理未转义的换行符和引号
            fixed_json = json_str

            # 修复换行符问题
            fixed_json = re.sub(r'\n(?=[^"]*"[^"]*"[^"]*$)', '\\n', fixed_json)
            fixed_json = re.sub(r'\r(?=[^"]*"[^"]*"[^"]*$)', '\\r', fixed_json)

            # 修复引号问题 - 在字符串内部的双引号前加转义
            fixed_json = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', fixed_json)

            # 修复无效的转义字符
            fixed_json = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', fixed_json)

            # 尝试解析修复后的JSON
            return json.loads(fixed_json)

        except json.JSONDecodeError as e2:
            print(f"修复后仍然无法解析JSON: {e2}")

            # 尝试提取关键信息
            try:
                # 提取label信息
                label_match = re.search(r'"label":\s*\[([^\]]+)\]', json_str)
                if label_match:
                    label_str = label_match.group(1)
                    # 解析label数组
                    label_parts = re.findall(r'\d+', label_str)
                    if label_parts:
                        label = [int(x) for x in label_parts]
                        return {"label": label, "symbolic_solution": ["JSON解析失败，但提取到label信息"]}

                # 如果无法提取label，返回默认值
                return default_result

            except Exception as e3:
                print(f"提取关键信息失败: {e3}")
                return default_result

def clean_json_string(json_str):
    if not json_str:
        return json_str
    
    # 移除可能导致问题的字符
    cleaned = json_str
    
    # 移除控制字符（除了换行符和制表符）
    cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', cleaned)
    
    # 修复常见的转义问题
    cleaned = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', cleaned)
    
    # 确保字符串内的引号正确转义
    cleaned = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', cleaned)
    
    return cleaned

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
        
        return None
    except Exception as e:
        print(f"提取label失败: {e}")
        return None

class SolverStage:

    def __init__(self):
        if Config.OPENAI_API_KEY is None:
            raise ValueError("OPENAI_API_KEY is not set")
        if Config.OPENAI_BASE_URL is None:
            self.client = openai.OpenAI(
                api_key=Config.OPENAI_API_KEY
            )
        else:
            self.client = openai.OpenAI(
                api_key=Config.OPENAI_API_KEY,
                base_url=Config.OPENAI_BASE_URL
            )
        self.model = Config.OPENAI_MODEL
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

    def call_meme_harmful_solver(self, meme_input, solver_prompt,
                                 base64_img: str,
                                 temperature: float = 0.2,
                                 max_tokens: int = 2048) -> dict:
        input_data = meme_input
        input_data["retrieved"] = clean_input(input_data["retrieved"])
        image_url = f"data:image/png;base64,{base64_img}"
        prompt = solver_prompt + f"""
                Input:
                image_url = {image_url}
                symbolic_description = {input_data.get("symbolic_description", "")}\n
                elements = {input_data.get("elements", "")}\n
                retrieved = {input_data.get("retrieved", "")}\n
                symbolic_context = {input_data.get("symbolic_context", "")}\n
                symbolic_plan = {input_data.get("symbolic_plan", "")}\n
                """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system",
                           "content": "You are an API. Please analyze the provided image and text.Respond ONLY with a valid JSON object and nothing else (In English)."},
                          {"role": "user", "content": [{"type":"text","text":prompt}]}
                          ],
                temperature=temperature,
                max_tokens=max_tokens,
                # response_format={"type": "json_object"},
            )
            raw_text = response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI error: {e}")
            raw_text = json.dumps({
                "reasoning": "Failed to call OpenAI API",
                "label": 0,
                "confidence": 0.0,
                "symbolic_solution": []
            })

        # print(f"GPT Raw Response: {repr(raw_text)}")  # 调试信息
        try:
            # 首先尝试直接解析
            raw_text = raw_text.replace(""", "\"").replace(""", "\"").replace("'", "'")
            result = json.loads(raw_text)
            return result
        except json.JSONDecodeError as e:
            print(f"Failed to parse GPT output: {e}")
            print(f"Raw text: {raw_text}")
            
            # 尝试使用安全解析
            try:
                result = safe_json_parse(raw_text, None)
                if result:
                    print("使用安全解析成功")
                    return result
            except Exception as e2:
                print(f"安全解析也失败: {e2}")
            
            # 尝试提取label信息
            try:
                label = extract_label_from_text(raw_text)
                if label:
                    print(f"从文本中提取到label: {label}")
                    return {
                        "reasoning": "Failed to parse GPT response, but extracted label from text",
                        "label": label,
                        "confidence": 0.0,
                        "symbolic_solution": ["JSON解析失败，但提取到label信息"]
                    }
            except Exception as e3:
                print(f"提取label失败: {e3}")
            
            # 返回一个默认结果避免程序崩溃
            return {
                "reasoning": "Failed to parse GPT response",
                "label": 0,
                "confidence": 0.0,
                "symbolic_solution": []
            }

    def run(self, dataset_config):
        """执行解决阶段，逐条处理并支持断点续跑"""
        print("--- Running Solver Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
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

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")
            base64_img = self.encode_image_to_base64(img_path)
            result = self.call_meme_harmful_solver(item, solver_prompt,base64_img)
            # print(f"result:{result}\n")
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "label": result["label"],
                "symbolic_description": item["symbolic_description"],
                "symbolic_solution": result["symbolic_solution"],
                "retrieved": item["retrieved"],
                "symbolic_context": item["symbolic_context"]
            }
            output.append(output_item)

            # 每处理一条就保存一次，防止崩溃丢失进度
            with open(dataset_config.solved_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)


        print(f"Solver stage completed. Results saved to: {dataset_config.solved_output}")
        print("--- Solver Stage Finished ---\n")


if __name__ == "__main__":
    from config import DatasetConfig

    dataset = "FHM"
    config = DatasetConfig(dataset)
    solver = SolverStage()
    solver.run(config)