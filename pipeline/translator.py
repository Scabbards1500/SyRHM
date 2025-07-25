# -*- coding: utf-8 -*-
import json
import os
import time
import openai
from prompts.translator.translator_prompt import translator_prompt
from config import Config
from utils.clean_data import clean_input


class TranslatorStage:
    """翻译阶段：将 meme 内容翻译为符号逻辑表达式"""

    def __init__(self):
        self.client = openai.OpenAI(
            api_key=Config.OPENAI_API_KEY,
            base_url=Config.OPENAI_BASE_URL
        )
        self.model = Config.OPENAI_MODEL
        self.translator_prompt = translator_prompt

    def call_gpt(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.2) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI error: {e}")
            return json.dumps({
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            })

    def generate_symbolic_description(self, meme_input) -> dict:
        input_data = {}
        if "retrieved" in meme_input:
            input_data["retrieved"] = [
                {k: v for k, v in dict(r).items() if k not in {"label", "image_path"}}
                for r in meme_input["retrieved"]
            ]
        prompt = self.translator_prompt + f"""
            Input:
            [Text]\n{input_data.get('text', '')}\n
            [Description]\n{input_data.get('description', '')}\n
            [Elements]\n{input_data.get('elements', '')}\n
            [Output]
        """

        gpt_output = self.call_gpt(prompt)

        cleaned = gpt_output.strip()

        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

        cleaned = cleaned.replace('\x00', '').replace('\x1a', '').replace('\x1b', '')

        try:
            parsed = json.loads(cleaned)
            parsed.setdefault("symbol_definition", [])
            parsed.setdefault("symbolic_logic", [])
            return parsed
        except json.JSONDecodeError as e:
            print("\n❌ JSON decode error!")
            print(f"Original GPT output:\n{gpt_output}")
            print(f"\nCleaned GPT output:\n{cleaned}")
            print(f"Exception: {e}\n")

            # 尝试从中提取有效部分（简陋修复法）
            try:
                partial = cleaned.split('"symbolic_logic":')[0] + '"symbolic_logic": []}'
                parsed = json.loads(partial)
                parsed["symbol_definition"] = parsed.get("symbol_definition", []) + ["⚠️ symbolic_logic parse failed"]
                parsed["symbolic_logic"] = []
                return parsed
            except Exception as e2:
                print("Secondary parse failed too:", e2)
                return {
                    "symbol_definition": ["ERROR: Could not parse output"],
                    "symbolic_logic": []
                }

    def generate_symbolic_context(self, entry: str) -> str:
        input_text = f"[Definition]\n{entry}"
        prompt = self.translator_prompt + f"\n\n[Input]\n{input_text}\n\n[Output]"
        gpt_output = self.call_gpt(prompt)
        return gpt_output

    def run(self, dataset_config, target_ids=None):
        """执行翻译阶段，逐条处理并支持断点续跑"""
        print("--- Running Translator Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.retrieved_output}")
        print(f"Output: {dataset_config.translated_output}")
        if target_ids:
            print(f"Target IDs: {target_ids}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.translated_output), exist_ok=True)

        # 读取已完成的id和已完成的output（支持断点续跑）
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.translated_output):
            try:
                with open(dataset_config.translated_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # 读取检索结果数据
        with open(dataset_config.retrieved_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 如果指定了target_ids，只处理指定的ID
        if target_ids:
            target_ids_set = set(target_ids)
            data = [item for item in data if item["id"] in target_ids_set]
            print(f"Filtered to {len(data)} target items")

        # 生成符号上下文（只需一次）
        symbolic_context = self.generate_symbolic_context(dataset_config.context_definition)

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"跳过已完成: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                retrieved = []
                root_text = item.get("text", "")
                root_description = item.get("description", "")
                root_elements = item.get("elements", "")
                root_entry = {"text": root_text, "description": root_description, "elements": root_elements}
                root_symbolic_desc = self.generate_symbolic_description(root_entry)

                # 处理检索到的相似 meme（跳过第一个，因为是自己）
                for r in item.get("retrieved", [])[1:]:
                    symbolic_desc = self.generate_symbolic_description(r)
                    retrieved.append({
                        **r,
                        "symbolic_description": {
                            "symbol_definition": symbolic_desc["symbol_definition"],
                            "symbolic_logic": symbolic_desc["symbolic_logic"]
                        }
                    })
                    time.sleep(1.5)  # 避免 API 调用频率过高

                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "elements": item["elements"],
                    "description": item["description"],
                    "symbolic_description": {
                        "symbol_definition": root_symbolic_desc["symbol_definition"],
                        "symbolic_logic": root_symbolic_desc["symbolic_logic"]
                    },
                    "retrieved": retrieved,
                    "symbolic_context": symbolic_context
                }
                output.append(output_item)

                # 每处理一条就保存一次，防止崩溃丢失进度
                with open(dataset_config.translated_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "elements": item.get("elements", []),
                    "description": item.get("description", ""),
                    "symbolic_description": {
                        "symbol_definition": ["ERROR: Could not translate"],
                        "symbolic_logic": []
                    },
                    "retrieved": item.get("retrieved", []),
                    "symbolic_context": symbolic_context
                }
                output.append(output_item)

                # 保存包含错误信息的结果
                with open(dataset_config.translated_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Translator stage completed. Results saved to: {dataset_config.translated_output}")
        print("--- Translator Stage Finished ---\n")


# 保持向后兼容的函数接口
client = openai.OpenAI(
    api_key=Config.OPENAI_API_KEY,
    base_url=Config.OPENAI_BASE_URL
)

TRANSLATOR_PROMPT = translator_prompt


def call_gpt(prompt: str, model: str = "gpt-4", max_tokens: int = 1024, temperature: float = 0.2) -> str:
    translator = TranslatorStage()
    return translator.call_gpt(prompt, model, max_tokens, temperature)


def generate_symbolic_description(entry: dict) -> dict:
    translator = TranslatorStage()
    return translator.generate_symbolic_description(entry)


def generate_symbolic_context(entry: str) -> str:
    translator = TranslatorStage()
    return translator.generate_symbolic_context(entry)


if __name__ == "__main__":
    from config import DatasetConfig

    dataset = "FHM"
    config = DatasetConfig(dataset)
    translator = TranslatorStage()
    translator.run(config)