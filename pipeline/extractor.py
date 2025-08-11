# -*- coding: utf-8 -*-
import json
import os
from config import Config
from utils.modle_caller import OpenAILLMModelCaller, QwenLLMModelCaller


class ExtractorStage:
    """Extraction stage: Convert retrieval results to Premise and Statement format"""

    def __init__(self, use_openai=False, use_llm=False):
        self.use_openai = use_openai
        self.use_llm = use_llm

        if self.use_llm:
            if self.use_openai:
                self.model_caller = OpenAILLMModelCaller()
            else:
                self.model_caller = QwenLLMModelCaller()

    def call_model(self, prompt: str, max_tokens: int = 4096, temperature: float = 0.2) -> str:
        """Call LLM model to extract key content"""
        try:
            result = self.model_caller.call_model(
                system_prompt="You are an API. Respond ONLY with a valid JSON object and nothing else.",
                user_content=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return json.dumps(result)  # Ensure return is string
        except Exception as e:
            print(f"Error calling model: {e}")
            return json.dumps({
                "premise": "ERROR: Could not extract premise",
                "statement": "ERROR: Could not extract statement"
            })

    def _extract_with_llm(self, context_definition: str, retrieved_items: list, item: dict, question: str) -> tuple:
        """Extract premise and statement using LLM"""
        # Prepare input for LLM
        retrieved_info = ""
        if retrieved_items and isinstance(retrieved_items, list):
            for i, ret_item in enumerate(retrieved_items[:3], 1):
                if isinstance(ret_item, dict):
                    img_name = ret_item.get("img", "")
                    score = ret_item.get("score", 0)
                    elements = ret_item.get("elements", [])
                    description = ret_item.get("description", "")

                    retrieved_info += f"  {i}. Image: {img_name}\n"
                    if score and score > 0:
                        retrieved_info += f"     Similarity: {score:.3f}\n"
                    if elements and isinstance(elements, list):
                        elements_str = ", ".join(str(elem) for elem in elements)
                        retrieved_info += f"     Elements: {elements_str}\n"
                    if description:
                        retrieved_info += f"     Description: {description}\n"

        # Prepare prompt for LLM
        prompt = f"""
        Based on the dataset context definition and retrieved information, extract and format the key content for premise and statement.
        
        Dataset Context Definition: {context_definition}
        
        Retrieved Related Images:
        {retrieved_info if retrieved_info else "None"}
        
        Query Image Information:
        - Image: {item.get('img', '')}
        - Elements: {', '.join(str(elem) for elem in item.get('elements', [])) if item.get('elements') else 'None'}
        - Description: {item.get('description', '')}
        
        Question: {question}
        
        Please provide a JSON response with two fields:
        1. "premise": A JSON object with "dataset_content" and "related_img1", "related_img2", etc. fields containing the most relevant retrieved information
        2. "statement": A clear statement that includes the query image details and the question. The description of Query Image can appropriately add details based on the Premise, but do not reduce the existing details.
        
        The premise should be structured as:
        {{
          "dataset_content": "brief dataset context",
          "related_img1": "key information about first related image",
          "related_img2": "key information about second related image",
          "related_img3": "key information about third related image"
        }}
        
        Focus on extracting the most important and relevant information for reasoning.
        """

        raw_text = self.call_model(prompt)

        try:
            parsed = json.loads(raw_text)
            premise = parsed.get("premise", "ERROR: Could not extract premise")
            statement = parsed.get("statement", "ERROR: Could not extract statement")
            return premise, statement
        except json.JSONDecodeError as e:
            print(f"\n❌ JSON decode error in LLM extraction!")
            print(f"Raw LLM output:\n{raw_text}")
            print(f"Exception: {e}\n")
            return "ERROR: Could not parse LLM output", "ERROR: Could not parse LLM output"

    def _format_premise(self, context_definition: str, retrieved_items: list) -> dict:
        """Format premise information as structured JSON

        Args:
            context_definition: Dataset context definition
            retrieved_items: List of retrieved image items

        Returns:
            Structured premise dictionary
        """
        premise = {
            "dataset_content": context_definition.strip() if context_definition else "No dataset context provided"
        }

        # Add retrieved image information
        if retrieved_items and isinstance(retrieved_items, list):
            for i, item in enumerate(retrieved_items[:3], 1):  # Only take top 3 most relevant
                if isinstance(item, dict):
                    img_name = item.get("img", "")
                    score = item.get("score", 0)
                    elements = item.get("elements", [])
                    description = item.get("description", "")

                    img_info = f"Image: {img_name}"
                    if score and score > 0:
                        img_info += f", Similarity: {score:.3f}"
                    if elements and isinstance(elements, list):
                        elements_str = ", ".join(str(elem) for elem in elements)
                        img_info += f", Elements: {elements_str}"
                    if description:
                        img_info += f", Description: {description}"

                    premise[f"related_img{i}"] = img_info
        else:
            premise["related_img1"] = "No related images found"

        return premise

    def _format_statement(self, item: dict, question: str) -> str:
        """Format statement information

        Args:
            item: Query image item data
            question: Question description

        Returns:
            Formatted statement string
        """
        # Get query image information
        img_name = item.get("img", "")
        elements = item.get("elements", [])
        description = item.get("description", "")

        statement_parts = []

        # Add query image information
        # if img_name:
        #     statement_parts.append(f"Query Image: {img_name}")

        # Add image elements information
        if elements and isinstance(elements, list):
            elements_str = ", ".join(str(elem) for elem in elements)
            statement_parts.append(f"Image Elements: {elements_str}")

        # Add image description information
        if description:
            statement_parts.append(f"Image Description: {description}")

        # Add question
        statement_parts.append(f"Question: {question}")

        return "\n".join(statement_parts)

    def run(self, dataset_config):
        """Execute extraction stage"""
        print("--- Running Extractor Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.retrieved_output}")
        print(f"Output: {dataset_config.extracted_output}")
        print(f"LLM Extraction: {'Enabled' if self.use_llm else 'Disabled'}")
        if self.use_llm:
            print(f"LLM Provider: {'OpenAI' if self.use_openai else 'Qwen'}")

        # Ensure output directory exists
        os.makedirs(os.path.dirname(dataset_config.extracted_output), exist_ok=True)

        # Check if input file exists
        if not os.path.exists(dataset_config.retrieved_output):
            print(f"Error: Retrieved results file not found: {dataset_config.retrieved_output}")
            print("Please run retrieval stage first.")
            return

        # Read retrieval result data
        try:
            with open(dataset_config.retrieved_output, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                print(f"Error: Expected list data, got {type(data)}")
                return

        except Exception as e:
            print(f"Error reading input file: {e}")
            return

        # Process each item
        output = []
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                print(f"Warning: Skipping invalid item at index {idx}")
                continue

            item_id = item.get("id", f"item_{idx}")
            print(f"\nProcessing {idx + 1}/{len(data)} (id={item_id})")

            try:
                # Build question description
                if dataset_config.dataset_name == "FHM":
                    question = "Does this image contain hate speech?"
                elif dataset_config.dataset_name == "MAMI":
                    question = "Does this image contain misogynistic content?"
                elif dataset_config.dataset_name == "HarM":
                    question = "Is this image harmful?"
                else:
                    question = "Is this image harmful?"

                # Format premise and statement
                if self.use_llm:
                    premise, statement = self._extract_with_llm(
                        dataset_config.context_definition,
                        item.get("retrieved", []),
                        item,
                        question
                    )
                else:
                    premise = self._format_premise(
                        dataset_config.context_definition,
                        item.get("retrieved", [])
                    )
                    statement = self._format_statement(item, question)

                # Build output item
                output_item = {
                    "id": item_id,
                    "img": item.get("img", ""),
                    "Premise": premise,
                    "Statement": statement
                }
                
                output.append(output_item)

            except Exception as e:
                print(f"Error processing item {item.get('id', 'unknown')}: {e}")
                # Even if it fails, save empty result to maintain data integrity
                output_item = {
                    "id": item.get("id", "unknown"),
                    "img": item.get("img", ""),
                    "Premise": f"ERROR: Could not extract premise - {str(e)}",
                    "Statement": f"ERROR: Could not extract statement - {str(e)}"
                }
                output.append(output_item)

        # Save results
        try:
            with open(dataset_config.extracted_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)
            print(f"✅ Results saved to: {dataset_config.extracted_output}")
        except Exception as e:
            print(f"❌ Error saving file: {e}")
            # Try using a safer save method
            try:
                with open(dataset_config.extracted_output, "w", encoding="utf-8") as f:
                    for i, item in enumerate(output):
                        if i > 0:
                            f.write("\n")
                        f.write(json.dumps(item, ensure_ascii=False, indent=2))
                print(f"✅ Backup save method successful")
            except Exception as e2:
                print(f"❌ Backup save method also failed: {e2}")
                raise

        print(f"Extractor stage completed. Results saved to: {dataset_config.extracted_output}")
        print("--- Extractor Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="MAMI", help="Dataset name (FHM/HarM/MAMI)")
    parser.add_argument("--use-llm", action="store_true", help="Use LLM for extraction")
    parser.add_argument("--use-openai", action="store_true", help="Use OpenAI LLM")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    extractor = ExtractorStage(use_llm=args.use_llm, use_openai=args.use_openai)
    extractor.run(config)
