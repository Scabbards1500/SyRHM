import re

from astor.source_repr import statements

from config import Config
from utils.modle_caller import QwenVLModelCaller, LocalVLMModelCaller
import base64
import json
import os
from prompts.solver_prompt import HarM_prompt, FHM_prompt, MultiOff_prompt
from utils.clean_data import *


def get_default_label(dataset_name):
    """Get default label based on dataset type"""
    if dataset_name == "FHM":
        return 0
    elif dataset_name == "HarM" or dataset_name == "HarM-P":
        return [0, 0]
    elif dataset_name == "MultiOff":
        return 0
    else:  # MAMI
        return [0, 0, 0, 0, 0]


class SolverStage:

    def __init__(self, use_api_model=False, api_model="openai", use_vlm=False, use_local_model=False,
                 local_vlm_model=None,
                 local_llm_model=None):
        self.use_api_model = use_api_model
        self.api_model = api_model
        self.use_vlm = use_vlm
        self.use_local_model = use_local_model

        if self.use_local_model and self.use_vlm:
            self.model_caller = local_vlm_model
        elif self.use_local_model and self.use_vlm == False:
            self.model_caller = local_llm_model
        elif self.use_api_model:
            if self.api_model == "qwen":
                self.model_caller = QwenVLModelCaller()
            else:
                raise ValueError(f"Unsupported API model: {self.api_model}")
        else:
            self.model_caller = QwenVLModelCaller()

    def encode_image_to_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def get_schema(self, dataset_name: str):
        schema = {}
        if dataset_name == "FHM":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]  # Must be 0 or 1
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }
        elif dataset_name == "HarM" or dataset_name == "HarM-P":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "array",
                        "items": [
                            {
                                "type": "integer",
                                "enum": [0, 1, 2]  # Harm Level
                            },
                            {
                                "type": "integer",
                                "enum": [0, 1, 2, 3, 4]  # Target Type
                            }
                        ],
                        "minItems": 2,
                        "maxItems": 2
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }
        elif dataset_name == "MAMI":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "array",
                        "items": {
                            "type": "integer",
                            "enum": [0, 1]  # Each dimension can only be 0 or 1
                        },
                        "minItems": 5,
                        "maxItems": 5
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }
        elif dataset_name == "MultiOff":
            schema = {
                "type": "object",
                "properties": {
                    "solution": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1
                    },
                    "label": {
                        "type": "integer",
                        "enum": [0, 1]  # Must be 0 or 1
                    }
                },
                "required": ["solution", "label"],
                "additionalProperties": False
            }
        return schema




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

    def _build_solver_input_text(self, input_data: dict, dataset: str) -> str:
        # Build input text based on new Planner/Translator output
        requirement_prompt = ""
        format_prompt = ""

        if dataset == "FHM":
            requirement_prompt = FHM_prompt[0]
            format_prompt = FHM_prompt[1]
        elif dataset == "HarM" or dataset == "HarM-P":
            requirement_prompt = HarM_prompt[0]
            format_prompt = HarM_prompt[1]
        elif dataset == "MultiOff":
            requirement_prompt = MultiOff_prompt[0]
            format_prompt = MultiOff_prompt[1]

        # print("requirement",requirement_prompt)
        # print("format",format_prompt)
        premise_data = input_data.get("Translated Premise", {})
        statement_data = input_data.get("Translated Statement", {})
        structured_input = self._format_structured_input(premise_data, statement_data)

        plan = json.dumps(input_data.get("Step by Step Plan", []), indent=2, ensure_ascii=False)

        # print("premise",premise)
        # print("statement",statement)
        # print("plan",plan)

        input_prompt = f"""
        {requirement_prompt}

        Input:

        ==================== PREMISE (Background Knowledge & Rules) ====================
        {structured_input['premise_section']}

        ==================== STATEMENT (Content to be Evaluated) ====================
        {structured_input['statement_section']}

        ==================== Step-by-Step Plan (from Planner) ====================
        {plan}

        Instructions for the Solver (read carefully and follow strictly):

        1) Execute the Planner's steps exactly, in order. Use step IDs ONLY as: Step 1, Step 2, Step 3, … (no substeps).

        2) Flexible step style (no fixed template), but EACH step MUST contain these fields (natural language is fine):
           - Goal: what this step is deciding.
           - Evidence: cite ONE minimal span from the STATEMENT or ONE minimal cue from related_img descriptions.
               • When you first quote a span/cue, assign it a short ID like [Q1], [Q2], … and then REUSE that ID later instead of re-quoting the same text.
               • Do NOT paste the same sentence twice across different steps; reuse [Q#].
               • If no evidence exists, write Evidence: (none).
           - Predicates: choose ONLY from the allowed set (dataset_content / related_img*), e.g., OffensiveSpeech, DiscriminatoryLanguage, Vulgarity, MockingOrBelittling, Satire, EmphasizesReligion, ContrastsOpinions, Threat/Violence. No invention.
           - Verdict: True / False / Unknown.
           - Rationale: 1–2 concise sentences. If you rely on earlier results, REFerence them as [S1], [S2], … (meaning “Step 1”, “Step 2”, etc.) and/or [Q#] for previously defined quotes.
           - Working Memory Update: add/remove up to 2 short items (≤12 words each) that future steps can reuse. Use [+] to add facts or predicates, [−] to refute/negate items.

        3) Related-Meme steps:
           - Compute CommonHarmfulFeature = overlap/majority of harmful predicates across related_img* ∩ dataset_content.
           - Report support strength: weak / moderate / strong.
           - It may reinforce but CANNOT create brand-new predicates not grounded in evidence.

        4) Synthesis / Consistency steps:
           - Synthesis MUST integrate at least two prior steps (cite as [S#]) to reach a combined verdict.
           - Consistency MUST flag contradictions or gaps (again citing [S#]/[Q#]) and resolve them if possible.

        5) Language constraints:
           - Avoid meta-verbs outside quotes (e.g., “Extract/Check/Verify/Determine/Assess/Using”). Write direct, declarative reasoning.
           - Keep quotes minimal. Prefer [Q#] references after first use.
           - No substeps, no restating the plan, no filler.

        6) Optional logic reference:
           - If helpful, you MAY name a reasoning rule in plain language (e.g., “direct entailment”, “definition match”, “contradiction”), but do NOT force formal FOL notation.

        7) Non-duplication rule:
           - NEVER output the same evidence text twice across different steps; reuse its [Q#] instead.

        Output Format:
        {format_prompt}

        Output (your solution):
        """

        return input_prompt

    def call_meme_harmful_solver_llm(self, schema, meme_input, dataset_config: str,
                                     temperature: float = 0.2, max_tokens: int = 4096) -> dict:
        input_data = meme_input
        if self.use_api_model and self.api_model == "openai":
            # OpenAI needs base64 format
            user_content = [
                {"type": "text",
                 "text": self._build_solver_input_text(input_data, dataset_config.dataset_name)},
            ]
        else:
            # Local model passes path directly
            user_content = [
                {"type": "text",
                 "text": self._build_solver_input_text(input_data, dataset_config.dataset_name)},
            ]

        try:
            result = self.model_caller.call_model(
                schema=schema,
                system_prompt="You are an expert in content safety analysis. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if (
                            self.use_api_model and self.api_model == "openai") else None,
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
            print(f"Model call error: {e}")
            return {
                "reasoning": "Failed to call model",
                "label": get_default_label(dataset_config.dataset_name),
                "confidence": 0.0,
                "solution": []
            }

    def call_meme_harmful_solver_vlm(self, meme_input, base64_img: str, dataset_config: str,
                                     temperature: float = 0.7, max_tokens: int = 4096) -> dict:
        """
        VLM version of meme harmfulness judgment, allowing the model to directly reference images for final judgment
        Maintains the same input/output format as the LLM version
        """
        input_data = meme_input

        if self.use_api_model and self.api_model == "openai":
            # OpenAI needs base64 format
            image_url = f"data:image/png;base64,{base64_img}"
            user_content = [
                {"type": "text",
                 "text": self._build_solver_input_text(input_data, dataset_config.dataset_name)
                         + "\nNote: You now have direct access to the image. Please examine the image content and use it to enhance your analysis while following the StepByStepPlan."},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        else:
            img_filename = os.path.basename(meme_input["img"])
            image_path = os.path.join(dataset_config.image_dir, img_filename)
            # print(image_path)
            user_content = [
                {"type": "text", "text": self._build_solver_input_text(input_data, dataset_config.dataset_name)
                                         + "\nNote: You now have direct access to the image. Please examine the image content and use it to enhance your analysis while following the StepByStepPlan."},
                {"type": "image", "image": image_path},
            ]

        try:
            result = self.model_caller.call_model(
                system_prompt=f"You are an expert in content safety analysis. Please analyze the provided image and text. Respond ONLY with a valid JSON object and nothing else (In English).",
                user_content=user_content,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )

            print(f"result:{result}")

            # Process results based on model type
            if self.use_api_model:
                # API model returns already parsed dictionary, but still needs fix_model_output processing
                result = fix_model_output(result)
                return result
            else:
                # Local model returns string, needs parsing
                result = fix_model_output(result)
                parsed = json.loads(json.dumps(result, ensure_ascii=False))
                return parsed
        except Exception as e:
            print(f"VLM Model call error: {e}")
            return {
                "reasoning": "Failed to call VLM model",
                "label": get_default_label(dataset_config.dataset_name),
                "confidence": 0.0,
                "solution": []
            }

    def call_meme_harmful_solver_with_retry(self, schema, meme_input, base64_img, dataset_config,
                                            temperature: float = 0.2, max_tokens: int = 4096,
                                            max_retries: int = 3) -> dict:
        """Meme harmfulness judgment with retry mechanism"""
        for attempt in range(max_retries):
            try:
                if self.use_vlm:
                    return self.call_meme_harmful_solver_vlm(meme_input, base64_img, dataset_config,
                                                             temperature,
                                                             max_tokens)
                else:
                    return self.call_meme_harmful_solver_llm(schema, meme_input,
                                                             dataset_config,
                                                             temperature, max_tokens)
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    # Last attempt failed, return default result
                    return {
                        "reasoning": f"All {max_retries} attempts failed: {str(e)}",
                        "label": get_default_label(dataset_config.dataset_name),
                        "confidence": 0.0,
                        "solution": [f"API call failed, retried {max_retries} times"]
                    }
                print(f"Retrying in 2 seconds...")
                import time
                time.sleep(2)  # Wait 2 seconds before retry

    def run(self, dataset_config):
        """Execute solving stage, process item by item and support resuming from breakpoint"""
        print("--- Running Solver Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        if self.use_local_model and self.use_vlm:
            print(f"Using model: Local VLM ({Config.LOCAL_VLM_PATH})")
        elif self.use_api_model:
            print(f"Using model: {self.api_model.upper()}")
        else:
            print(f"Using model: Qwen")
        print(f"Input: {dataset_config.planned_output}")
        print(f"Output: {dataset_config.solved_output}")
        print(f"Mode: {'VLM' if self.use_vlm else 'LLM'}")

        # Ensure output directory exists
        os.makedirs(os.path.dirname(dataset_config.solved_output), exist_ok=True)

        # Get corresponding solver prompt
        schema = self.get_schema(dataset_config.dataset_name)

        # Read completed ids and completed output (support resuming from breakpoint)
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.solved_output):
            try:
                with open(dataset_config.solved_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # Read planning result data
        with open(dataset_config.planned_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        for idx, item in enumerate(data):
            if item["id"] in finished_ids:
                print(f"Skipping completed: {item['id']}")
                continue

            img_filename = os.path.basename(item["img"])
            img_path = os.path.join(dataset_config.image_dir, img_filename)
            if not os.path.exists(img_path):
                print(f"Missing image: {img_path}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item['id']}) - {'VLM' if self.use_vlm else 'LLM'} mode")
            base64_img = self.encode_image_to_base64(img_path)

            # Choose different calling methods based on mode, using retry mechanism
            result = self.call_meme_harmful_solver_with_retry(schema, item, base64_img, dataset_config)

            # Build final output
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "label": result.get("label", get_default_label(dataset_config.dataset_name)),
                "solution": result.get("solution", []),
            }
            output.append(output_item)

            # Save after each item to prevent progress loss from crashes
            with open(dataset_config.solved_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Solver stage completed. Results saved to: {dataset_config.solved_output}")
        print("--- Solver Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="FHM", help="Dataset name (FHM/HarM/HarM-P)")
    parser.add_argument("--use_api_model", action="store_true", help="Whether to use API model")
    parser.add_argument("--api_model", choices=['openai', 'qwen', 'claude'], default='openai', help="Choose API model type")
    parser.add_argument("--use_vlm", action="store_true", help="Whether to use VLM mode (directly reference images)")
    parser.add_argument("--use_local_model", action="store_true", help="Whether to use local model")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")

    # Initialize local model (if needed)
    local_vlm_model = None
    if args.use_local_model and args.use_vlm:
        local_vlm_model = LocalVLMModelCaller()

    solver = SolverStage(use_api_model=args.use_api_model, api_model=args.api_model, use_vlm=args.use_vlm,
                         use_local_model=args.use_local_model, local_vlm_model=local_vlm_model)
    solver.run(config)