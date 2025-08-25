# -*- coding: utf-8 -*-
import json
import os
import time
from prompts.translator.translator_prompt import translator_prompt
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller, LocalLLMModelCaller,LocalVLMModelCaller

class TranslatorStage:
    """翻译阶段：将 meme 内容翻译为符号逻辑表达式"""

    def __init__(self, use_openai=False, use_local_model=False, local_llm_model=None):
        self.use_openai = use_openai
        self.use_local_model = use_local_model

        if self.use_local_model:
            self.model_caller = local_llm_model
        elif self.use_openai:
            self.model_caller = OpenAILLMModelCaller()
        else:
            self.model_caller = QwenLLMModelCaller()
        self.translator_prompt = translator_prompt

    def call_model(self, prompt: str,schema, max_tokens: int = 4096, temperature: float = 0.2) -> str:
        try:
            # 会导致Qwen API报错
            system_prompt = """
            You are a JSON-only API for structured content translation.

            You must return ONLY a single, valid JSON object.
            - Do NOT repeat the output format multiple times.
            - Do NOT add commentary or clarification.
            - The output must be a single instance of the requested JSON structure.

            If uncertain, do your best based on the input. But never explain — just return one clean JSON object.
            """
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt=system_prompt,
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}
            )
            # 步骤 1: 提取干净 JSON 字符串
            print("result",result)
            parsed = json.loads(result)
            return parsed
        except Exception as e:
            print(f"\nresult:{result}\n")
            print(f"Error calling model: {e}")
            return json.dumps({
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            })

    def build_translate_premise_schema(self,related_num=3):
        related_imgs = {
            f"related_img{i}": {
                "type": "array",
                "items": {"type": "string"},
            } for i in range(1, related_num + 1)
        }

        schema = {
            "type": "object",
            "properties": {
                "translated_dataset_content": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "translated_related_imgs": {
                    "type": "object",
                    "properties": related_imgs,
                    "required": [f"related_img{i}" for i in range(1, related_num + 1)],
                    "additionalProperties": False
                }
            },
            "required": ["translated_dataset_content", "translated_related_imgs"],
            "additionalProperties": False
        }
        return schema

    def translate_premise_to_symbolic(self, premise_data) -> dict:
        """将 Premise 翻译成符号语言"""
        schema = self.build_translate_premise_schema(related_num=3)
        try:
            # 构建翻译提示词
            prompt = f"""
            Please translate the following premise information into First-Order Logic Formula expressions.

            Input Premise:
            {json.dumps(premise_data, indent=2, ensure_ascii=False)}

            Requirements:
            1. Translate dataset_content into  First-Order Logic Formula
            2. Translate each related_img into  First-Order Logic Formula
            3. Use clear, concise symbolic notation
            4. Return in JSON format with translated_dataset_content and translated_related_imgs
            5. Return a deduplicated list; do not repeat any statement.
            
            **Expected Output:**  
            Please return a JSON object with the following structure:
            
            ```json
            {{
                "translated_dataset_content": [
                    "symbolic logic translation of dataset's context",
                ],
                "translated_related_imgs": {{
                    "related_img1": [
                        "symbolic logic translation of key factual content from first retrieved image1 (if any)",
                    ],
                    "related_img2": [
                        "symbolic logic translation of key factual content from retrieved image2 (if any)",
                      
                    ],
                    "related_img3": [
                        "symbolic logic translation of key factual content from retrieved image3 (if any)",
                      
                    ]
                }}
            }}
            
            Note:The contents should be logical sentences.
            """

            raw_text = self.call_model(prompt,schema)
            return raw_text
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
        schema = {
            "type": "object",
            "properties": {
                "translated_query_meme": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "elements": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "description": {
                            "type": "array",
                            "items": {"type": "string"},
                        }
                    },
                    "required": ["text", "elements", "description"],
                    "additionalProperties": False
                },
                "translated_question": {"type": "string"}
            },
            "required": ["translated_query_meme", "translated_question"],
            "additionalProperties": False
        }

        try:
            # 构建翻译提示词

            prompt = f"""
            You are a semantic translator. Your job is to convert a natural language **statement** into symbolic First-Order Logic (FOL), capturing the deep conceptual structure of the meme described.

            Input Statement:
            {json.dumps(statement_data, indent=2, ensure_ascii=False)}

            Requirements:
            1. Translate `query_meme` into symbolic form in three parts: `text`, `elements`, and `description`.
            2. Specifically:
                i) - `text`: refers to the caption or text overlay **inside** the image (not a symbolic summary). Translate it using `TextOverlay(...)` or `ContainsText(...)` notation.
                ii) `elements`: List **important semantic elements** in symbolic form. Go beyond superficial tags like `ContainsText` — instead, use specific expressions such as:
                    - Character(x) ∧ Named(x, Hitler)
                    - TextOverlay(x) ∧ Conveys(x, ValueByCharacter)
                    - Person(x) ∧ Holds(x, Phone)
                iii) `description`: Translate each **high-level statement** or **interpretive insight** into one FOL expression. Focus on:
                    - Intent
                    - Emotional tone
                    - Contrast
                    - Implication
                    - Satire, irony, exaggeration, and humor
            
            3. Translate each sentence in the description independently — **do not skip implicit meanings or high-level interpretations**.
            4. Avoid repetition, and ensure each logic formula captures a **distinct semantic or rhetorical function**.


            **Expected Output:**  
            Please return a JSON object with the following structure:
            
            ```json
            {{
                "translated_query_meme": {{
                    "text": "FOL expression translation of text",
                    "elements": [
                        "FOL expression translation of elements",
                      
                    ],
                    "description": [
                        "FOL expression translation of description",
                     
                    ]
                }},
                "translated_question": "FOL expression translation of question"
            }}
            
            Note:The contents should be logical sentences.
            """

            raw_text = self.call_model(prompt,schema)
            return raw_text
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
        schema = {
            "type": "object",
            "properties": {
                "symbolic_definitions": {
                    "type": "array",
                    "items": {"type": "string"},
                }
            },
            "required": ["symbolic_definitions"],
            "additionalProperties": False
        }

        try:
            # 构建符号定义提示词
            prompt = f"""
            You are an expert in symbolic representation and formal semantics. Given the following **Premise Data** and **Statement Data**, generate a short list of **non-obvious symbolic definitions** that help understand the data.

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
            
            1. Only include definitions that are *non-trivial* and *domain-relevant* (e.g., implicit hate, stereotypes, gender bias, etc.).
            2. Avoid generic or obvious terms like "ContainsImage", "ContainsText", "ContainsScene", "ContainsCharacter".
            3. Avoid repeating similar meanings (e.g., don't include both "HateSpeech" and "DehumanizingSpeech" unless they are clearly distinct).
            4. Strictly follow this format for each line:
               `"Symbol(x): x is definition"`
            5. Only include definitions when they truly aid reasoning or disambiguation.

            
            Examples:
            - "TargetedAttack(a, b): entity a expresses verbal or symbolic aggression toward entity b based on identity or beliefs"
            - "Dishwasher(m): meme m refers to a woman as a dishwasher, implying gender stereotypes about domestic roles"

            **Expected Output:**  
            Please return a JSON object with the following structure:
            
            ```json
            {{
                "symbolic_definitions": [
                    "symbolic logic translation of Premise Data and Statement Data",
                ]
            }}
            
            Note:The contents should be logical sentences.
            """

            raw_text = self.call_model(prompt,schema)
            return raw_text

        except Exception as e:
            print(f"Error generating symbolic definition: {e}")
            return ["ERROR: Could not generate symbolic definition"]

    def run(self, dataset_config):
        """执行翻译阶段"""
        print("--- Running Translator Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local LLM ({Config.LOCAL_LLM_PATH})")
        else:
            print(f"Using model: {'OpenAI' if self.use_openai else 'Qwen'}")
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
                        "dataset_content": translated_premise.get("translated_dataset_content",
                                                                  ["ERROR: Could not translate"]),
                        "related_img1": translated_premise.get("translated_related_imgs", {}).get("related_img1", [
                            "ERROR: Could not translate"]),
                        "related_img2": translated_premise.get("translated_related_imgs", {}).get("related_img2", [
                            "ERROR: Could not translate"]),
                        "related_img3": translated_premise.get("translated_related_imgs", {}).get("related_img3", [
                            "ERROR: Could not translate"])
                    },
                    "Translated Statement": {
                        "query_meme": {
                            "text": translated_statement.get("translated_query_meme", {}).get("text",
                                                                                              "ERROR: Could not translate"),
                            "elements": translated_statement.get("translated_query_meme", {}).get("elements", [
                                "ERROR: Could not translate"]),
                            "description": translated_statement.get("translated_query_meme", {}).get("description", [
                                "ERROR: Could not translate"])
                        },
                        "question": translated_statement.get("translated_question", "ERROR: Could not translate")
                    }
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