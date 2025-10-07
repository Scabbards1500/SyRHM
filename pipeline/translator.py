# -*- coding: utf-8 -*-
import json
import os
import time
from prompts.translator_prompt import system_prompt
from config import Config
from utils.modle_caller import QwenLLMModelCaller


class TranslatorStage:
    """Translation stage: Translate meme content into symbolic logic expressions"""

    def __init__(self, use_api_model=False, api_model="openai", use_local_model=False, local_llm_model=None):
        self.use_api_model = use_api_model
        self.api_model = api_model
        self.use_local_model = use_local_model

        if self.use_local_model:
            self.model_caller = local_llm_model
        elif self.use_api_model:
            if self.api_model == "qwen":
                self.model_caller = QwenLLMModelCaller()
            else:
                raise ValueError(f"Unsupported API model: {self.api_model}")
        else:
            self.model_caller = QwenLLMModelCaller()

    def call_model(self, prompt: str, schema, max_tokens: int = 4096, temperature: float = 0.7) -> str:
        try:
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt=system_prompt,
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}
            )
            # Process results based on model type
            print("result", result)
            if self.use_api_model:
                # API model returns already parsed dictionary
                return result
            else:
                # Local model returns string, needs parsing
                parsed = json.loads(result)
                return parsed
        except Exception as e:
            print(f"\nresult:{result}\n")
            print(f"Error calling model: {e}")
            return json.dumps({
                "translated_dataset_content": ["ERROR: Could not parse output"],
                "translated_related_imgs": {},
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

    def combine_nature_symbol(self, natural_text, symbolic_text):
        """Combine natural language and symbolic language text, handle different data types"""
        print(f"=== combine_nature_symbol called ===")
        # print(f"natural_text type: {type(natural_text)}")
        # print(f"natural_text: {natural_text}")
        # print(f"symbolic_text type: {type(symbolic_text)}")
        # print(f"symbolic_text: {symbolic_text}")

        # If input has issues, raise error directly
        if natural_text is None and symbolic_text is None:
            raise ValueError("Both natural_text and symbolic_text are None")

        # Handle dict type natural_text (related_img case)
        if isinstance(natural_text, dict):
            # Extract description field as natural language content
            natural_desc = natural_text.get('description', '')
            print(f"Extracted description from dict: {natural_desc}")

            if isinstance(symbolic_text, list):
                # If symbolic_text is a list, return list format
                if natural_desc.strip():
                    result = [natural_desc] + symbolic_text
                else:
                    result = symbolic_text
            else:
                # If symbolic_text is a string
                symbolic_str = str(symbolic_text) if symbolic_text is not None else ""
                if natural_desc.strip() and symbolic_str.strip():
                    result = natural_desc + "\n" + symbolic_str
                elif natural_desc.strip():
                    result = natural_desc
                elif symbolic_str.strip():
                    result = symbolic_str
                else:
                    result = "No content available"

        # Handle string type natural_text
        elif isinstance(natural_text, str):
            if isinstance(symbolic_text, list):
                # If symbolic_text is a list, return list format
                if natural_text.strip():
                    result = [natural_text] + symbolic_text
                else:
                    result = symbolic_text
            else:
                # If symbolic_text is a string
                symbolic_str = str(symbolic_text) if symbolic_text is not None else ""
                if natural_text.strip() and symbolic_str.strip():
                    result = natural_text + "\n" + symbolic_str
                elif natural_text.strip():
                    result = natural_text
                elif symbolic_str.strip():
                    result = symbolic_str
                else:
                    result = "No content available"

        # Handle list type natural_text
        elif isinstance(natural_text, list):
            if isinstance(symbolic_text, list):
                # Both are lists, merge directly
                result = natural_text + symbolic_text
            else:
                # symbolic_text is a string
                natural_str = '\n'.join(str(item) for item in natural_text)
                symbolic_str = str(symbolic_text) if symbolic_text is not None else ""
                if natural_str.strip() and symbolic_str.strip():
                    result = natural_str + "\n" + symbolic_str
                elif natural_str.strip():
                    result = natural_str
                else:
                    result = symbolic_str

        # Other cases
        else:
            natural_str = str(natural_text) if natural_text is not None else ""
            if isinstance(symbolic_text, list):
                if natural_str.strip():
                    result = [natural_str] + symbolic_text
                else:
                    result = symbolic_text
            else:
                symbolic_str = str(symbolic_text) if symbolic_text is not None else ""
                if natural_str.strip() and symbolic_str.strip():
                    result = natural_str + "\n" + symbolic_str
                elif natural_str.strip():
                    result = natural_str
                else:
                    result = symbolic_str

        print(f"result type: {type(result)}")
        print(f"result: {result}")
        print(f"=== combine_nature_symbol end ===\n")
        return result

    def translate_premise_to_symbolic(self, premise_data) -> dict:
        """Translate Premise into symbolic language"""
        schema = self.build_translate_premise_schema(related_num=3)
        try:
            # Build translation prompt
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
               - **ONLY define predicates that are NOT self-explanatory or require clarification**
               - **DO NOT define obvious predicates** like:
                 - Layout types: TwoPanelLayout(x), SinglePanelLayout(x) (obvious from name)
                 - Basic features: Man(x), Person(x), Bald(x), WearsSuit(x) (obvious from name)
                 - Text functions: TextTop(...), TextBottom(...), TextOverlay(...) (obvious from name)
                 - Simple properties: DarkBackground(x), StageBackground(x) (obvious from name)
               - **ONLY define predicates that need explanation** such as:
                 - Abstract concepts: Attack(x), Violent(x), Dehumanizing(x)
                 - Complex relationships: Conveys(x, message), Contrasts(x, y), Emphasizes(x, y)
                 - Semantic interpretations: Important(Property(x)), Satire(Sensationalism(x))
                 - Specialized meanings: MockingHateCrime(x), HateSpeech(x)
               - Use clear, descriptive format: "PredicateName(x): x is a description of what this predicate means"
               - Keep definitions minimal - only include what's truly necessary for understanding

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

            **Final reminder: Only include symbolic definitions for predicates that are NOT self-explanatory!**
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
        """Translate Statement into symbolic language"""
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
            # Build translation prompt

            prompt = f"""
            You are a semantic translator. Your job is to convert a natural language **statement** into symbolic First-Order Logic (FOL), capturing the deep conceptual structure of the meme described.

            **IMPORTANT: Be selective with symbolic definitions - only define what truly needs explanation!**

            Input Statement:
            {json.dumps(statement_data, indent=2, ensure_ascii=False)}

            Requirements:
            1. Translate `query_meme` into symbolic form in three parts: `text`, `elements`, and `description`.
            2. Specifically:
                i) `text`: translate raw caption/overlay as `TextTop(...)`, `TextBottom(...)`, `ContainsText(...)`, etc.
                ii) `elements`: list **important visible features** in FOL, such as:
                    - Man(x), WearsSuit(x), Bald(x)
                    - Character(x) ∧ Named(x, Hitler)
                    - Holds(x, Phone), NeutralExpression(x), DarkBackground(x)
                iii) `description`: 
                    - Combine relevant `elements` and `text` into the **antecedent** (left side of →).
                    - Place **semantic conclusions** in the **consequent** (right side of →).
                    - Example:
                      "Man(x) ∧ WearsSuit(x) ∧ Bald(x) ∧ TextTop('its their character', x) ∧ TextBottom('not their color that matters', x) ∧ NeutralExpression(x) ∧ DarkBackground(x) → (Important(Character(x)) ∧ ¬Important(Color(x)))"
                    - This ensures each formula is grounded in concrete elements while capturing meaning.
            
            3. For `symbolic_definitions`:
               - ONLY define predicates that are NOT self-explanatory.
               - Skip obvious ones like Person(x), Man(x), Bald(x), WearsSuit(x), TextTop(...), etc.
               - Define only abstract/conceptual ones, e.g.:
                 - Important(Character(x)): character traits are valued
                 - ¬Important(Color(x)): skin color is not valued
            
            4. Each description should be a **distinct implication formula** (no duplicates).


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
            Ensure conciseness: Do not duplicate formulas; each sentence should add distinct meaning.
            Note:
             -The contents should be logical sentences,do not reply with empty content
             -**Reduce extra spaces**
            **Final reminder: Only include symbolic definitions for predicates that are NOT self-explanatory!**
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
        Merge symbolic_definitions from Premise and Statement, deduplicate and maintain order.
        """
        seen = set()
        merged = []

        # Process premise's symbolic definitions
        if premise_sym_defs:
            for d in premise_sym_defs:
                if d not in seen and d != "ERROR: Could not generate symbolic definitions":
                    seen.add(d)
                    merged.append(d)

        # Process statement's symbolic definitions
        if statement_sym_defs:
            for d in statement_sym_defs:
                if d not in seen and d != "ERROR: Could not generate symbolic definitions":
                    seen.add(d)
                    merged.append(d)

        return merged

    def run(self, dataset_config):
        """Execute translation stage"""
        print("--- Running Translator Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local LLM ({Config.LOCAL_LLM_PATH})")
        elif self.use_api_model:
            print(f"Using model: {self.api_model.upper()}")
        else:
            print(f"Using model: Qwen")
        print(f"Input: {dataset_config.extracted_output}")
        print(f"Output: {dataset_config.translated_output}")

        # Ensure output directory exists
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

        # Read extraction result data (including Premise and Statement)
        with open(dataset_config.extracted_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        # No longer need to generate symbolic context, as we now directly translate Premise and Statement
        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"Skipping completed: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                # Get Premise and Statement data
                premise_data = item.get("Premise", {})
                statement_data = item.get("Statement", {})

                # Translate Premise to symbolic language
                translated_premise = self.translate_premise_to_symbolic(premise_data)

                # Translate Statement to symbolic language
                translated_statement = self.translate_statement_to_symbolic(statement_data)

                # Merge symbolic definitions (introduce formal language)
                all_symbolic_defs = self.merge_symbolic_definitions(
                    translated_premise.get("symbolic_definitions", []),
                    translated_statement.get("symbolic_definitions", [])
                )
                # Merge dataset_content
                natural_dataset_content = premise_data.get('dataset_content', '')
                symbolic_dataset_content = translated_premise.get("translated_dataset_content",
                                                                  ["ERROR: Could not translate"])
                item_dataset_content = self.combine_nature_symbol(natural_dataset_content, symbolic_dataset_content)

                # Dynamically process related_imgs
                translated_related_imgs = translated_premise.get("translated_related_imgs", {})
                item_related_imgs = {}

                # Get all related_img keys
                related_img_keys = [key for key in premise_data.keys() if key.startswith('related_img')]

                print(f"Found {len(related_img_keys)} related_img keys: {related_img_keys}")

                for key in related_img_keys:
                    natural_content = premise_data.get(key, {})  # This is a dictionary
                    symbolic_content = translated_related_imgs.get(key, ["ERROR: Could not translate"])

                    print(f"Processing {key}:")
                    print(f"  natural_content type: {type(natural_content)}")
                    print(f"  symbolic_content type: {type(symbolic_content)}")

                    # Call merge method
                    try:
                        combined_content = self.combine_nature_symbol(natural_content, symbolic_content)
                        item_related_imgs[key] = combined_content
                    except Exception as e:
                        print(f"Error combining {key}: {e}")
                        # If merge fails, raise error directly
                        raise

                print(f"item_related_imgs: {item_related_imgs}\n")

                # Process Statement part
                query_meme = statement_data.get("query_meme", {})
                translated_query_meme = translated_statement.get("translated_query_meme", {})

                # Merge text
                natural_text = query_meme.get("text", '')
                symbolic_text = translated_query_meme.get("text", "ERROR: Could not translate")
                item_text = self.combine_nature_symbol(natural_text, symbolic_text)

                # Merge elements
                natural_elements = query_meme.get("elements", [])
                symbolic_elements = translated_query_meme.get("elements", ["ERROR: Could not translate"])
                item_elements = self.combine_nature_symbol(natural_elements, symbolic_elements)

                # Merge description
                natural_description = query_meme.get("description", '')
                symbolic_description = translated_query_meme.get("description", ["ERROR: Could not translate"])
                item_description = self.combine_nature_symbol(natural_description, symbolic_description)

                # Merge question
                natural_question = statement_data.get("question", '')
                symbolic_question = translated_statement.get("translated_question", "ERROR: Could not translate")
                item_question = self.combine_nature_symbol(natural_question, symbolic_question)

                # Build output item
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": all_symbolic_defs,
                    "Translated Premise": {
                        "dataset_content": item_dataset_content,
                        **item_related_imgs
                    },
                    "Translated Statement": {
                        "query_meme": {
                            "text": item_text,
                            "elements": item_elements,
                            "description": item_description
                        },
                        "question": item_question
                    }
                }
                output.append(output_item)

                # Save after each item to prevent progress loss from crashes
                with open(dataset_config.translated_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # Save empty result even if failed to maintain data integrity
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

                # Save result containing error information
                with open(dataset_config.translated_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Translator stage completed. Results saved to: {dataset_config.translated_output}")
        print("--- Translator Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="FHM", help="Dataset name (FHM/HarM/HarM-P)")
    parser.add_argument("--use_api_model", action="store_true", help="Whether to use API model")
    parser.add_argument("--api_model", choices=['openai', 'qwen', 'claude'], default='openai', help="Choose API model type")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    translator = TranslatorStage(use_api_model=args.use_api_model, api_model=args.api_model)
    translator.run(config)