import openai
import json
import os
from prompts.solver.FHM_solver_prompt import solver_prompt as FHM_prompt
from prompts.solver.HarM_solver_prompt import solver_prompt as HarM_prompt
from prompts.solver.MAMI_solver_prompt import solver_prompt as MAMI_prompt
from config import Config
from utils.clean_data import clean_input
def clean_input(retrieved_list):
    cleaned = []
    for r in retrieved_list:
        r = dict(r)
        if "label" in r:
            del r["label"]
        if "image_path" in r:
            del r["image_path"]
        cleaned.append(r)
    return cleaned

class SolverStage:
    """解决阶段：基于计划生成最终解决方案和标签"""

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

    def get_solver_prompt(self, dataset_name: str):
        """根据数据集名称获取对应的 prompt"""
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM":
            return HarM_prompt
        elif dataset_name == "MAMI":
            return MAMI_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def call_meme_harmful_solver(self, meme_input, solver_prompt,
                                 temperature: float = 0.2,
                                 max_tokens: int = 1024) -> dict:
        input_data = {}
        if "retrieved" in meme_input:
            input_data["retrieved"] = clean_input(meme_input["retrieved"])
        prompt = solver_prompt + f"""
                Input:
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
                           "content": "You are an API. Respond ONLY with a valid JSON object and nothing else."},
                          {"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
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
            result = json.loads(raw_text)
            return result
        except json.JSONDecodeError as e:
            print(f"Failed to parse GPT output: {e}")
            print(f"Raw text: {raw_text}")
            # 返回一个默认结果避免程序崩溃
            return {
                "reasoning": "Failed to parse GPT response",
                "label": 0,
                "confidence": 0.0,
                "symbolic_solution": []
            }

    def run(self, dataset_config, target_ids=None):
        """执行解决阶段，逐条处理并支持断点续跑"""
        print("--- Running Solver Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
        if target_ids:
            print(f"Target IDs: {target_ids}")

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

        # 如果指定了target_ids，只处理指定的ID
        if target_ids:
            target_ids_set = set(target_ids)
            data = [item for item in data if item["id"] in target_ids_set]
            print(f"Filtered to {len(data)} target items")

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"跳过已完成: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                result = self.call_meme_harmful_solver(item, solver_prompt)
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "label": result.get("label", 0),
                    "confidence": result.get("confidence", 0.0),
                    "reasoning": result.get("reasoning", ""),
                    "symbolic_description": item.get("symbolic_description", {}),
                    "symbolic_plan": item.get("symbolic_plan", []),
                    "symbolic_solution": result.get("symbolic_solution", []),
                    "elements": item.get("elements", []),
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": item.get("symbolic_context", "")
                }
                output.append(output_item)

                # 每处理一条就保存一次，防止崩溃丢失进度
                with open(dataset_config.solved_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "label": 0,
                    "confidence": 0.0,
                    "reasoning": "ERROR: Could not solve",
                    "symbolic_description": item.get("symbolic_description", {}),
                    "symbolic_plan": item.get("symbolic_plan", []),
                    "symbolic_solution": [],
                    "elements": item.get("elements", []),
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": item.get("symbolic_context", "")
                }
                output.append(output_item)

                # 保存包含错误信息的结果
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