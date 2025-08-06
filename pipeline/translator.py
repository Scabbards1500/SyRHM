# -*- coding: utf-8 -*-
import json
import os
import time
from prompts.translator.translator_prompt import translator_prompt
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller


class TranslatorStage:
    """翻译阶段：将 meme 内容翻译为符号逻辑表达式"""

    def __init__(self, use_openai=False):
        self.use_openai = use_openai
        if self.use_openai:
            self.model_caller = OpenAILLMModelCaller()
        else:
            self.model_caller = QwenLLMModelCaller()
        self.translator_prompt = translator_prompt

    def call_model(self, prompt: str, max_tokens: int = 4096, temperature: float = 0.2) -> str:
        try:
            # response_format={"type": "json_object"} 会导致Qwen API报错
            result = self.model_caller.call_model(
                system_prompt="You are an API. Respond ONLY with a valid JSON object and nothing else.",
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return json.dumps(result)  # 确保返回的是字符串
        except Exception as e:
            print(f"Error calling model: {e}")
            return json.dumps({
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            })

    def generate_symbolic_description(self, meme_input) -> dict:
        input_data = meme_input
        prompt = self.translator_prompt + f"""
            Input:
            [Text]\n{input_data.get('text', '')}\n
            [Description]\n{input_data.get('description', '')}\n
            [Elements]\n{input_data.get('elements', '')}\n
            [Output]
        """

        raw_text = self.call_model(prompt)

        try:
            parsed = json.loads(raw_text)
            parsed.setdefault("symbol_definition", [])
            parsed.setdefault("symbolic_logic", [])
            return parsed
        except json.JSONDecodeError as e:
            print("\n❌ JSON decode error!")
            print(f"Raw GPT output:\n{raw_text}")
            print(f"Exception: {e}\n")
            return {
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            }

    def generate_symbolic_context(self, entry: str) -> str:
        input_text = f"[Definition]\n{entry}"
        prompt = self.translator_prompt + f"\n\n[Input]\n{input_text}\n\n[Output]"
        raw_text = self.call_model(prompt)
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as e:
            print("\n❌ JSON decode error!")
            print(f"Raw GPT output:\n{raw_text}")
            print(f"Exception: {e}\n")
            item = {
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            }
            return item

    def run(self, dataset_config):
        """执行翻译阶段"""
        print("--- Running Translator Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.retrieved_output}")
        print(f"Output: {dataset_config.translated_output}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.translated_output), exist_ok=True)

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

        # 生成符号上下文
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
                    # "description": item["description"],
                    "symbolic_description": {
                        "symbol_definition": root_symbolic_desc["symbol_definition"],
                        "symbolic_logic": root_symbolic_desc["symbolic_logic"]
                    },
                    "retrieved": retrieved,
                    "symbolic_context": symbolic_context
                }
                # print(f"**********************:{output_item}")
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




if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="MAMI", help="数据集名称 (FHM/HarM/MAMI)")
    parser.add_argument("--use_openai", action="store_true", help="是否使用OpenAI GPT-4o模型")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    translator = TranslatorStage(use_openai=args.use_openai)
    translator.run(config)