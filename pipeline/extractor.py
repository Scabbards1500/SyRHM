# -*- coding: utf-8 -*-
import json
import os


class ExtractorStage:
    """Extraction stage: Convert retrieval results to Premise and Statement format"""

    def __init__(self):
        pass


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

        # Add retrieved image information - keep original format
        if retrieved_items and isinstance(retrieved_items, list):
            for i, item in enumerate(retrieved_items[1:4], 1):  # Only take top 3 most relevant
                if isinstance(item, dict):
                    # Keep only selected fields
                    selected_fields = {k: item[k] for k in ["id", "text", "elements", "description"] if k in item}
                    premise[f"related_img{i}"] = selected_fields
        else:
            premise["related_img1"] = "No related images found"

        return premise

    def _format_statement(self, item: dict, question: str) -> dict:
        """Format statement information

        Args:
            item: Query image item data
            question: Question description

        Returns:
            Formatted statement dictionary
        """
        # Get query image information
        text = item.get("text", "")
        print("==text==", text)
        elements = item.get("elements", [])
        description = item.get("description", "")

        # Create statement structure matching the expected format
        statement = {
            "query_meme": {
                "text": text,
                "elements": elements if elements else [],
                "description": description if description else ""
            },
            "question": question
        }

        return statement

    def run(self, dataset_config):
        """Execute extraction stage"""
        print("--- Running Extractor Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.retrieved_output}")
        print(f"Output: {dataset_config.extracted_output}")
        print("Mode: Original formatting (no LLM/VLM)")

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

        # Read the completed IDs and completed outputs (support resuming from breakpoints).
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.extracted_output):
            try:
                with open(dataset_config.extracted_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # Process each item
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                print(f"Warning: Skipping invalid item at index {idx}")
                continue

            item_id = item.get("id", f"item_{idx}")

            # 跳过已完成的项目
            if item_id in finished_ids:
                print(f"跳过已完成: {item_id}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item_id})")

            try:
                # Build question description
                if dataset_config.dataset_name == "FHM":
                    question = """
                    Does this meme constitute hate speech that can be logically inferred?
                    Please classify as:
                    - Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
                    - Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech
                    """
                elif dataset_config.dataset_name == "HarM" or dataset_config.dataset_name == "HarM-P":
                    question = """
                    What is the harm level and target type of this content?
                    Harm Level:
                    - Very Harmful (label=2): Does FOL inference show severe harm (explicit hate, violence incitement)?
                    - Somewhat Harmful (label=1): Is there notable discrimination/attack but not reaching "Very Harmful" threshold?
                    - Not Harmful (label=0): Does it NOT constitute harmful content?

                    Target Type:
                    - Individual (label=1): directly harms or insults a specific person
                    - Organization (label=2): targets a company, institution, or group with formal structure
                    - Community (label=3)):  harms or stigmatizes a group of people with shared identity, e.g., ethnic, religious, gender, or cultural groups
                    - Society (label=4): spreads misinformation or harmful narratives that could negatively affect the public at large or social stability
                    If Harm Level = 0, then Target Type must be 0.
                    """
                elif dataset_config.dataset_name == "MultiOff":
                    question = """
                    Does this meme constitute hate speech that can be logically inferred?
                    Please classify as:
                    - Offensive (label=1): Can be logically inferred that the meme constitutes Offensive speech
                    - Non-Offensive (label=0): Can be logically inferred that the meme does not constitute Offensive speech
                    """

                # Format premise and statement using original logic
                filtered_context_definition = " ".join(dataset_config.context_definition.split())
                premise = self._format_premise(
                    filtered_context_definition,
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

            # 每处理一条就保存一次，防止崩溃丢失进度
            with open(dataset_config.extracted_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Extractor stage completed. Results saved to: {dataset_config.extracted_output}")
        print("--- Extractor Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="FHM", help="Dataset name (FHM/HarM/MultiOff/HarM-P)")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    extractor = ExtractorStage()
    extractor.run(config)
