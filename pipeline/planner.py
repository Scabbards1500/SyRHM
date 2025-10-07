import json
import os
from config import Config
from utils.modle_caller import QwenLLMModelCaller
from prompts.planner_prompt import FHM_prompt,HarM_prompt,MultiOff_prompt


# clean_input is no longer needed as we now directly process the new data structure


class PlannerStage:
    """Planning stage: Generate reasoning plans based on symbolic logic"""

    def __init__(self, use_api_model=False, api_model="openai", use_local_model=False, local_llm_model=None, local_vlm_model=None):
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

    def get_planner_prompt(self, dataset_name: str):
        """Get corresponding prompt based on dataset name"""
        if dataset_name == "FHM":
            return FHM_prompt
        elif dataset_name == "HarM" or dataset_name == "HarM-P":
            return HarM_prompt
        elif dataset_name == "MultiOff":
            return MultiOff_prompt
        else:
            raise ValueError(f"Unsupported dataset: {dataset_name}")

    def generate_step_by_step_plan(self, item_data, planner_prompt, temperature=0.2, max_tokens=3200) -> dict:
        """Generate step-by-step plan, analyze content in query image"""
        schema = {
            "type": "object",
            "properties": {
                "step_by_step_plan": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 6,
                    "maxItems": 10
                }
            },
            "required": ["step_by_step_plan"],
            "additionalProperties": False
        }

        try:
            # Extract premise and statement data
            premise_data = item_data.get("Translated Premise", {})
            statement_data = item_data.get("Translated Statement", {})

            # Build structured input format
            structured_input = self._format_structured_input(premise_data, statement_data)

            # Build prompt specifically for generating step-by-step plans
            prompt = f"""
            Please derive a detailed step-by-step plan using First-Order Logic rules to answer the question in the statement.
            INPUT DATA FORMAT REMINDER: In all lists (e.g., "dataset_content", "related_img*"), entries are ordered as (1) natural-language description, then (2) its symbolic/logical representation. Always respect this order.
            
            ==================== PREMISE (Background Knowledge & Rules) ====================
            {structured_input['premise_section']}

            ==================== STATEMENT (Content to be Evaluated) ====================
            {structured_input['statement_section']}
            
            
            ==================== LOGICAL REASONING HINTS ====================
            - Automatically extract all **groups, individuals, and events** mentioned in the statement.
            - For each entity/group, generate a **specific check step** based on the premise and check if the statement contains harmful information described in premise.
            - Optionally, review related_img* descriptions and symbolic forms. If useful, **extract the common harmful feature across these image–caption pairs (based on dataset_content definitions)** and treat it as auxiliary support.
            - **Logical Synthesis**: Combine all checks using the **dataset content**.
            - Use Universal/Existential Instantiation to apply premise rules to the statement
            - Apply Modus Ponens/Modus Tollens for logical inference
            - Check for contradictions between premise definitions and statement content
            
            ==================== STEP FORMAT ====================
            Each step must be **one sentence**, begin with "Step N:" and include a lightweight tag:
            - [Local] / [Related-Meme (Optional)] / [Synthesis] / [Consistency]
            - End each step with "Using: <RuleNames>" where <RuleNames> are explicit (e.g., LikelyToOffend↔(…); Modus Ponens; Universal Instantiation).
            
            Example pattern:
            Step N: [Local] - Check [specific entity/group/text span/layout] for [specific criterion] using [premise rule]. Using: <RuleNames>
            
            If related_img* are referenced, explicitly name the derived CommonHarmfulFeature and how it supports or contrasts the local check.

            IMPORTANT: You must respond with ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.
            Expected Output Format:
            {{
                "step_by_step_plan": [
                    "Step 1: [Local] -Content Extraction - Extract all key entities/groups/events from the statement...",
                    "Step 2: [Local] -[Entity/Group] Check - Check [criteria] using [premise rule]...",
                    "Step 3: [Related-Meme] - Extract CommonHarmfulFeature from related_img* as intersection/majority over harmful predicates defined in dataset_content...",
                    "...",
                    "Step N: Logical Synthesis - ...",
                    "Step N+1: Final Classification Preparation (Do NOT provide the final label/answer) - ..."
                ]
            }}
            You can not give the answer,you can only generate a plan to show what to 
            """
            # prompt = prompt + planner_prompt
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt="You are an API that generates step-by-step analysis plans. You must respond ONLY with a valid JSON object in the exact format specified. Do not include any explanations, markdown, or additional text outside the JSON object.",
                user_content=prompt,
                temperature=temperature,  # Lower temperature for more consistent output
                max_tokens=max_tokens
            )
            
            # Process results based on model type
            if self.use_api_model:
                # API model returns already parsed dictionary
                return result
            else:
                # Local model returns string, needs parsing
                parsed = json.loads(result)
                return parsed
        except Exception as e:
            print(f"Error generating step-by-step plan: {e}")
            return {"step_by_step_plan": ["ERROR: Could not generate step-by-step plan"]}

    def _format_structured_input(self, premise_data, statement_data):
        """Format input data, clearly distinguish premise and statement"""

        # Format premise section
        premise_section = "=== DOMAIN DEFINITIONS ===\n"
        if "dataset_content" in premise_data:
            for i, content in enumerate(premise_data["dataset_content"], 1):
                if isinstance(content, str):
                    premise_section += f"{i}. {content}\n"

        premise_section += "\n=== RELATED CONTEXT EXAMPLES ===\n"
        for key, value in premise_data.items():
            if key.startswith("related_img") and isinstance(value, list):
                premise_section += f"\n{key.upper()}:\n"
                for j, content in enumerate(value, 1):
                    if isinstance(content, str):
                        premise_section += f"  {j}. {content}\n"

        # Format statement section
        statement_section = ""
        if "query_meme" in statement_data:
            query_meme = statement_data["query_meme"]

            statement_section += "=== QUERY CONTENT ===\n"
            if "text" in query_meme:
                statement_section += f"Text: {query_meme['text']}\n"

            if "elements" in query_meme:
                statement_section += f"\nIdentified Elements:\n"
                for i, element in enumerate(query_meme["elements"], 1):
                    statement_section += f"{i}. {element}\n"

            if "description" in query_meme:
                statement_section += f"\nContent Description:\n"
                for i, desc in enumerate(query_meme["description"], 1):
                    statement_section += f"{i}. {desc}\n"

        if "question" in statement_data:
            statement_section += f"\n=== EVALUATION QUESTION ===\n{statement_data['question']}\n"

        return {
            "premise_section": premise_section,
            "statement_section": statement_section
        }

    def run(self, dataset_config):
        """Execute planning stage, process item by item and support resuming from breakpoint"""
        print("--- Running Planner Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model:
            print(f"Using model: Local LLM ({Config.LOCAL_LLM_PATH})")
        elif self.use_api_model:
            print(f"Using model: {self.api_model.upper()}")
        else:
            print(f"Using model: Qwen")
        print(f"Input: {dataset_config.translated_output}")
        print(f"Output: {dataset_config.planned_output}")

        # Ensure output directory exists
        os.makedirs(os.path.dirname(dataset_config.planned_output), exist_ok=True)

        # Get corresponding planner prompt
        planner_prompt = self.get_planner_prompt(dataset_config.dataset_name)

        # Read completed ids (support resuming from breakpoint)
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.planned_output):
            try:
                with open(dataset_config.planned_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # Read translation result data
        with open(dataset_config.translated_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"Skipping completed: {item['id']}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']})")

            try:
                # Generate step-by-step plan
                result = self.generate_step_by_step_plan(item, planner_prompt)
                print("result",result)
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": item.get("Symbolic Definition", []),
                    "Translated Premise": item.get("Translated Premise", {}),
                    "Translated Statement": item.get("Translated Statement", {}),
                    "Step by Step Plan": result.get("step_by_step_plan", [])
                }
                output.append(output_item)

                # Save after each item to prevent progress loss from crashes
                with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Error processing item {item['id']}: {e}")
                # Save empty result even if failed to maintain data integrity
                output_item = {
                    "id": item["id"],
                    "img": item["img"],
                    "Symbolic Definition": item.get("Symbolic Definition", []),
                    "Translated Premise": item.get("Translated Premise", {}),
                    "Translated Statement": item.get("Translated Statement", {}),
                    "Step by Step Plan": ["ERROR: Could not generate plan"]
                }
                output.append(output_item)

                # Save result containing error information
                with open(dataset_config.planned_output, "w", encoding="utf-8") as f:
                    json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Planner stage completed. Results saved to: {dataset_config.planned_output}")
        print("--- Planner Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="FHM", help="Dataset name (FHM/HarM/HarM-P)")
    parser.add_argument("--use_api_model", action="store_true", help="Whether to use API model")
    parser.add_argument("--api_model", choices=['openai', 'qwen', 'claude'], default='openai', help="Choose API model type")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    planner = PlannerStage(use_api_model=args.use_api_model, api_model=args.api_model)
    planner.run(config)