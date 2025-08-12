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

    def translate_premise_to_symbolic(self, premise_data) -> dict:
        """将 Premise 翻译成符号语言"""
        try:
            # 构建翻译提示词
            prompt = f"""
            Please translate the following premise information into symbolic logic expressions.
            
            Input Premise:
            {json.dumps(premise_data, indent=2, ensure_ascii=False)}
            
            Requirements:
            1. Translate dataset_content into symbolic logic
            2. Translate each related_img into symbolic logic
            3. Use clear, concise symbolic notation
            4. Return in JSON format with translated_dataset_content and translated_related_imgs
            
            Output format:
            {{
                "translated_dataset_content": [
                    "symbolic logic expression 1",
                    "symbolic logic expression 2",
                    "symbolic logic expression 3"
                ],
                "translated_related_imgs": {{
                    "related_img1": [
                        "symbolic logic expression 1",
                        "symbolic logic expression 2",
                        "symbolic logic expression 3"
                    ],
                    "related_img2": [
                        "symbolic logic expression 1",
                        "symbolic logic expression 2",
                        "symbolic logic expression 3"
                    ],
                    "related_img3": [
                        "symbolic logic expression 1",
                        "symbolic logic expression 2",
                        "symbolic logic expression 3"
                    ]
                }}
            }}
            """
            
            raw_text = self.call_model(prompt)
            parsed = json.loads(raw_text)
            return parsed
        except Exception as e:
            print(f"Error translating premise: {e}")
            return {
                "translated_dataset_content": "ERROR: Could not translate premise",
                "translated_related_imgs": {
                    "related_img1": "ERROR: Could not translate",
                    "related_img2": "ERROR: Could not translate",
                    "related_img3": "ERROR: Could not translate"
                }
            }

    def translate_statement_to_symbolic(self, statement_data) -> dict:
        """将 Statement 翻译成符号语言"""
        try:
            # 构建翻译提示词
            prompt = f"""
            Please translate the following statement information into symbolic logic expressions.
            
            Input Statement:
            {json.dumps(statement_data, indent=2, ensure_ascii=False)}
            
            Requirements:
            1. Translate query_meme information into symbolic logic
            2. Translate question into symbolic logic
            3. Use clear, concise symbolic notation
            4. Return in JSON format with translated_query_meme and translated_question
            
            Output format:
            {{
                "translated_query_meme": {{
                    "text": "symbolic logic expression",
                    "elements": [
                        "symbolic logic expression 1",
                        "symbolic logic expression 2"
                    ],
                    "description": [
                        "symbolic logic expression 1",
                        "symbolic logic expression 2",
                        "symbolic logic expression 3"
                    ]
                }},
                "translated_question": "symbolic logic expression"
            }}
            """
            
            raw_text = self.call_model(prompt)
            parsed = json.loads(raw_text)
            return parsed
        except Exception as e:
            print(f"Error translating statement: {e}")
            return {
                "translated_query_meme": {
                    "text": "ERROR: Could not translate",
                    "elements": "ERROR: Could not translate",
                    "description": "ERROR: Could not translate"
                },
                "translated_question": "ERROR: Could not translate"
            }

    def generate_symbolic_definition(self, premise_data: dict, statement_data: dict) -> list:
        """生成符号定义，介绍形式语言"""
        try:
            # 构建符号定义提示词
            prompt = f"""
            Please generate symbolic definitions for the following premise and statement data.
            
            Premise Data:
            {json.dumps(premise_data, indent=2, ensure_ascii=False)}
            
            Statement Data:
            {json.dumps(statement_data, indent=2, ensure_ascii=False)}
            
            Requirements:
            1. Generate clear, concise symbolic definitions
            2. Use the format: "Symbol(x): x is description"
            3. Only include definitions that are not obvious or need clarification
            4. Skip very simple concepts to save tokens
            5. Focus on domain-specific terms and relationships
            
            Examples:
            - "Contains(x, y): x contains element y"
            - "MemeImage(x): x is the meme image"
            
            Return as a list of strings.
            """
            
            raw_text = self.call_model(prompt)
            try:
                parsed = json.loads(raw_text)
                if isinstance(parsed, list):
                    return parsed
                elif isinstance(parsed, dict) and "symbolic_definitions" in parsed:
                    return parsed["symbolic_definitions"]
                else:
                    return ["ERROR: Invalid symbolic definition format"]
            except json.JSONDecodeError:
                # 尝试解析为列表格式
                try:
                    import ast
                    return ast.literal_eval(raw_text)
                except:
                    return ["ERROR: Could not parse symbolic definitions"]
                    
        except Exception as e:
            print(f"Error generating symbolic definition: {e}")
            return ["ERROR: Could not generate symbolic definition"]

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
        print(f"Input: {dataset_config.extracted_output}")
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

        # 读取提取结果数据（包含 Premise 和 Statement）
        with open(dataset_config.extracted_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 不再需要生成符号上下文，因为我们现在直接翻译 Premise 和 Statement
        
        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"跳过已完成: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                # 获取 Premise 和 Statement 数据
                premise_data = item.get("Premise", {})
                statement_data = item.get("Statement", {})
                
                # 翻译 Premise 为符号语言
                translated_premise = self.translate_premise_to_symbolic(premise_data)
                
                # 翻译 Statement 为符号语言
                translated_statement = self.translate_statement_to_symbolic(statement_data)
                
                # 生成符号定义（介绍形式语言）
                symbolic_definition = self.generate_symbolic_definition(premise_data, statement_data)
                
                # 构建输出项
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": symbolic_definition,
                    "Translated Premise": {
                        "dataset_content": translated_premise.get("translated_dataset_content", ["ERROR: Could not translate"]),
                        "related_img1": translated_premise.get("translated_related_imgs", {}).get("related_img1", ["ERROR: Could not translate"]),
                        "related_img2": translated_premise.get("translated_related_imgs", {}).get("related_img2", ["ERROR: Could not translate"]),
                        "related_img3": translated_premise.get("translated_related_imgs", {}).get("related_img3", ["ERROR: Could not translate"])
                    },
                    "Translated Statement": {
                        "query_meme": {
                            "text": translated_statement.get("translated_query_meme", {}).get("text", "ERROR: Could not translate"),
                            "elements": translated_statement.get("translated_query_meme", {}).get("elements", ["ERROR: Could not translate"]),
                            "description": translated_statement.get("translated_query_meme", {}).get("description", ["ERROR: Could not translate"])
                        },
                        "question": translated_statement.get("translated_question", "ERROR: Could not translate")
                    }
                }
                
                output.append(output_item)

                # 每处理一条就保存一次，防止崩溃丢失进度
                with open(dataset_config.translated_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)
                
                # 避免 API 调用频率过高
                time.sleep(1.5)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # 即使失败也要保存空结果，保持数据完整性
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": ["ERROR: Could not generate symbolic definition"],
                    "Translated Premise": {
                        "dataset_content": ["ERROR: Could not translate premise"],
                        "related_img1": ["ERROR: Could not translate"],
                        "related_img2": ["ERROR: Could not translate"],
                        "related_img3": ["ERROR: Could not translate"]
                    },
                    "Translated Statement": {
                        "query_meme": {
                            "text": "ERROR: Could not translate",
                            "elements": ["ERROR: Could not translate"],
                            "description": ["ERROR: Could not translate"]
                        },
                        "question": "ERROR: Could not translate"
                    }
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