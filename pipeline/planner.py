
import openai
import json
import os
from prompts.planner.FHM_planner_prompt import planner_prompt as FHM_prompt
from prompts.planner.HarM_planner_prompt import planner_prompt as MMF_prompt
from prompts.planner.MAMI_planner_prompt import planner_prompt as MAMI_prompt
from config import Config

class PlannerStage:
    """规划阶段：基于符号逻辑生成推理计划"""
    
    def __init__(self):
        self.client = openai.OpenAI(
            api_key=Config.OPENAI_API_KEY,
            base_url=Config.OPENAI_BASE_URL
        )
        self.model = Config.OPENAI_MODEL
    
    def get_planner_prompt(self, dataset_name: str):
        """根据数据集名称获取对应的 prompt"""
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM":
            return MMF_prompt
        elif dataset_name == "MAMI":
            return MAMI_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def call_meme_harmful_planner(self, meme_input, planner_prompt,
                                  temperature: float = 0.2,
                                  max_tokens: int = 1024) -> dict:
        prompt = planner_prompt + f"""
                Input:
                symbolic_description = {json.dumps(meme_input["symbolic_description"], indent=2, ensure_ascii=False)}
                elements = {json.dumps(meme_input.get("elements", []), ensure_ascii=False)}
                retrieved = {json.dumps(meme_input["retrieved"], indent=2, ensure_ascii=False)}
                symbolic_context = {meme_input["symbolic_context"]}
                """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system","content": "You are an API. Respond ONLY with a valid JSON object and nothing else."},{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
                # response_format={"type": "json_object"},
            )
            raw_text = response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI error: {e}")
            raw_text = ""
        result = json.loads(raw_text)
        return result

    def run(self, dataset_config):
        """执行规划阶段"""
        print("--- Running Planner Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.translated_output}")
        print(f"Output: {dataset_config.planned_output}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.planned_output), exist_ok=True)
        
        # 获取对应的 planner prompt
        planner_prompt = self.get_planner_prompt(dataset_config.dataset_name)
        
        # 读取翻译结果数据
        with open(dataset_config.translated_output, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        output = []
        for idx, item in enumerate(data):
            print(f"\nProcessing {idx + 1}/{len(data)}")

            result = self.call_meme_harmful_planner(item, planner_prompt)
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "symbolic_description": item["symbolic_description"],
                "symbolic_plan": result["symbolic_plan"],
                "retrieved": item["retrieved"],
                "symbolic_context": item["symbolic_context"]
            }
            output.append(output_item)
            
            # 实时保存结果
            with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Planner stage completed. Results saved to: {dataset_config.planned_output}")
        print("--- Planner Stage Finished ---\n")

if __name__ == "__main__":
    from config import DatasetConfig
    
    dataset = "MAMI"
    config = DatasetConfig(dataset)
    planner = PlannerStage()
    planner.run(config)