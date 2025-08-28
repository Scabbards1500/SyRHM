# -*- coding: utf-8 -*-
import json
import os
import time
from prompts.translator.translator_prompt import system_prompt
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller, LocalLLMModelCaller, LocalVLMModelCaller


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

    def call_model(self, prompt: str, schema, max_tokens: int = 4096, temperature: float = 0.2) -> str:
        try:
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt=system_prompt,
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}
            )
            # 步骤 1: 提取干净 JSON 字符串
            print("result", result)
            parsed = json.loads(result)
            return parsed
        except Exception as e:
            print(f"\nresult:{result}\n")
            print(f"Error calling model: {e}")
            return json.dumps({
                "symbol_definition": ["ERROR: Could not parse output"],
                "symbolic_logic": []
            })

    def build_translate_premise_schema(self, related_num=3):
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
                },
                "symbolic_definitions": {
                    "type": "array",
                    "items": {"type": "string"},
                }
            },
            "required": ["translated_dataset_content", "translated_related_imgs", "symbolic_definitions"],
            "additionalProperties": False
        }
        return schema

    def translate_premise_to_symbolic(self, premise_data) -> dict:
        """将 Premise 翻译成符号语言"""
        schema = self.build_translate_premise_schema(related_num=5)
        try:
            # 构建翻译提示词
            prompt = f"""
            Please translate the following premise information into **First-Order Logic (FOL)** expressions, 
            in a structured and concise format suitable for automated reasoning.

            Input Premise:
            {json.dumps(premise_data, indent=2, ensure_ascii=False)}

            ### Requirements:
            1. For **dataset_content**:
               - Provide a *core logical formula* summarizing the main constraint.
               - If there are **explicit definitions** (e.g., "attack" includes violent/dehumanizing/etc.), expand them into equivalence formulas (↔).
               - Keep the set minimal but complete, avoid redundancy.

            2. For each **related_img**:
               - Translate the meme's **key factual content** and **intended message** into FOL, including:
                   - Layout type (e.g., TwoPanelLayout, SinglePanel)
                   - Character / Person features (e.g., AfricanAmericanMan, HistoricalFigure)
                   - Text overlays relevant to the semantic meaning (use TextTop('...') / TextBottom('...'))
                   - Facial expression, posture, background if relevant
               - Map these factual elements to **semantic conclusions** in the meme:
                   - e.g., Important(Character(x)), ¬Important(Color(x)), Cheering(...), Satire(...)
               - **Do NOT include the full description text** or irrelevant visual elements.
               - Combine all relevant elements and semantic conclusions into a **single FOL formula if possible**, using → for implication.

               - **Example for guidance**:
                 Description: "Two images of the same person; top text: 'its their character', bottom text: 'not their color that matters'. The meme emphasizes character over appearance."
                 → FOL:
                 "∀x (TwoPanelLayout(x) ∧ AfricanAmericanMan(x) ∧ TextTop('its their character', x) ∧ TextBottom('not their color that matters', x) ∧ NeutralExpression(x) ∧ DarkBackground(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))"

            3. For **symbolic_definitions**:
               - Define all predicates and symbols used in the FOL expressions
               - Use clear, descriptive format: "PredicateName(x): x is a description of what this predicate means"
               - Include definitions for layout types, character features, text functions, and semantic predicates
               - Example: "TwoPanelLayout(x): x is an image with two panels", "Important(Property(x)): Property x is considered significant"

            4. Use clear, concise symbolic notation:
               - Quantifiers: ∀ (for all), ∃ (there exists)
               - Logical connectives: ∧, ∨, ¬, →, ↔
               - Define special predicates when needed (e.g., violent(x), mocking_hate_crime(x), important(x)).

            5. Output in JSON format with the structure:
            ```json
            {{
                "translated_dataset_content": [
                    "core FOL formula",
                    "expanded definitions if any"
                ],
                "translated_related_imgs": {{
                    "related_img1": [
                        "FOL factual translation + semantic conclusion"
                    ],
                    "related_img2": [...],
                    "related_img3": [...]
                }},
                "symbolic_definitions": [
                    "PredicateName(x): x is a description",
                    "AnotherPredicate(x, y): x and y have relationship"
                ]
            }}
            ```

            Ensure conciseness: Do not duplicate formulas; each sentence should add distinct meaning.
            Focus on **key elements + logical implications**.
            """
            raw_text = self.call_model(prompt, schema)
            return raw_text
        except Exception as e:
            print(f"Error translating premise: {e}")
            return {
                "translated_dataset_content": "ERROR: Could not translate premise",
                "translated_related_imgs": {
                    "related_img1": "ERROR: Could not translate",
                    "related_img2": "ERROR: Could not translate",
                    "related_img3": "ERROR: Could not translate"
                },
                "symbolic_definitions": ["ERROR: Could not generate symbolic definitions"]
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
                "translated_question": {"type": "string"},
                "symbolic_definitions": {
                    "type": "array",
                    "items": {"type": "string"},
                }
            },
            "required": ["translated_query_meme", "translated_question", "symbolic_definitions"],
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

            3. For **symbolic_definitions**:
               - Define all predicates and symbols used in the FOL expressions
               - Use clear, descriptive format: "PredicateName(x): x is a description of what this predicate means"
               - Include definitions for text functions, character features, and semantic predicates
               - Example: "TextOverlay(x): x contains text overlay", "Conveys(x, message): x conveys the message"

            4. Translate each sentence in the description independently — **do not skip implicit meanings or high-level interpretations**.
            5. Avoid repetition, and ensure each logic formula captures a **distinct semantic or rhetorical function**.
            6. Return a deduplicated list,do not repeat any statement.

            **Expected Output:**  
            Please return a JSON object with the following structure:

            ```json
            {{
                "translated_query_meme": {{
                    "text": "FOL expression translation of text",
                    "elements": [
                        "FOL expression translation of elements",
                        ...
                    ],
                    "description": [
                        "FOL expression translation of description",
                    ]
                }},
                "translated_question": "FOL expression translation of question",
                "symbolic_definitions": [
                    "PredicateName(x): x is a description",
                    "AnotherPredicate(x, y): x and y have relationship"
                ]
            }}

            Note:The contents should be logical sentences,do not reply with empty content
            """

            raw_text = self.call_model(prompt, schema)
            return raw_text
        except Exception as e:
            print(f"Error translating statement: {e}")
            return {
                "translated_query_meme": {
                    "text": "ERROR: Could not translate",
                    "elements": "ERROR: Could not translate",
                    "description": "ERROR: Could not translate"
                },
                "translated_question": "ERROR: Could not translate",
                "symbolic_definitions": ["ERROR: Could not generate symbolic definitions"]
            }

    def merge_symbolic_definitions(self, premise_sym_defs: list, statement_sym_defs: list) -> list:
        """
        合并 Premise 和 Statement 的 symbolic_definitions，去重并保持顺序。
        """
        seen = set()
        merged = []

        # 处理premise的symbolic definitions
        if premise_sym_defs:
            for d in premise_sym_defs:
                if d not in seen and d != "ERROR: Could not generate symbolic definitions":
                    seen.add(d)
                    merged.append(d)

        # 处理statement的symbolic definitions
        if statement_sym_defs:
            for d in statement_sym_defs:
                if d not in seen and d != "ERROR: Could not generate symbolic definitions":
                    seen.add(d)
                    merged.append(d)

        return merged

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

                # 合并符号定义（介绍形式语言）
                all_symbolic_defs = self.merge_symbolic_definitions(
                    translated_premise.get("symbolic_definitions", []),
                    translated_statement.get("symbolic_definitions", [])
                )

                # 构建输出项
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": all_symbolic_defs,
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