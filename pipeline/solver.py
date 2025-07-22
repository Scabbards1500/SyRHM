import openai
import json
import os
from prompts.solver.FHM_solver_prompt import solver_prompt as FHM_prompt
from prompts.solver.HarM_solver_prompt import solver_prompt as HarM_prompt
from prompts.solver.MAMI_solver_prompt import solver_prompt as MAMI_prompt
from config import Config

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
        prompt = solver_prompt + f"""
                Input:
                symbolic_description = {json.dumps(meme_input["symbolic_description"], indent=2, ensure_ascii=False)}
                elements = {json.dumps(meme_input.get("elements", []), ensure_ascii=False)}
                retrieved = {json.dumps(meme_input["retrieved"], indent=2, ensure_ascii=False)}
                symbolic_context = {meme_input["symbolic_context"]}
                symbolic_plan = {json.dumps(meme_input["symbolic_plan"], indent=2, ensure_ascii=False)}
                """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system","content": "You are an API. Respond ONLY with a valid JSON object and nothing else."},{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
            # response_format={"type": "json_object"},
        )
        raw_text = response.choices[0].message.content
        print(f"GPT Raw Response: {repr(raw_text)}")  # 调试信息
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
                "confidence": 0.0
            }

    def run(self, dataset_config):
        """执行解决阶段"""
        print("--- Running Solver Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.solved_output), exist_ok=True)
        
        # 获取对应的 solver prompt
        solver_prompt = self.get_solver_prompt(dataset_config.dataset_name)
        
        # 读取规划结果数据
        with open(dataset_config.planned_output, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        output = []
        for idx, item in enumerate(data):
            print(f"\nProcessing {idx + 1}/{len(data)}")
            result = self.call_meme_harmful_solver(item, solver_prompt)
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
            
            # 实时保存结果
            with open(dataset_config.solved_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Solver stage completed. Results saved to: {dataset_config.solved_output}")
        print("--- Solver Stage Finished ---\n")

if __name__ == "__main__":
    from config import DatasetConfig
    
    dataset = "MAMI"
    config = DatasetConfig(dataset)
    solver = SolverStage()
    solver.run(config)