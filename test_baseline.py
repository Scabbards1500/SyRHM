import os
import json
import base64
import argparse
import sys
from typing import Dict, List, Union, Optional

# Add project root to path to import config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import Config, DatasetConfig
from utils.modle_caller import LocalVLMModelCaller


class LocalDatasetJudger:
    """Universal local dataset judger class supporting different dataset label formats"""

    def __init__(self, dataset_name: str):
        if dataset_name not in ['FHM', 'MAMI', 'HarM','MultiOff','HarM-P']:
            raise ValueError("dataset_name must be one of 'FHM', 'MAMI','MultiOff' or 'HarM'")
        self.dataset_name = dataset_name

        # Get context definition from config based on dataset
        dataset_config = DatasetConfig(dataset_name=self.dataset_name, mode='test')
        self.context_definition = dataset_config.context_definition

        # Initialize local model caller
        try:
            self.model_caller = LocalVLMModelCaller()
            print(f"✅ Local model loaded successfully: {Config.LOCAL_VLM_PATH}")
        except Exception as e:
            print(f"❌ Failed to load local model: {e}")
            raise

    def judge(self, image_path: str) -> dict:
        """Judges a single image and returns the result."""
        image_id = os.path.basename(image_path)

        try:
            # Use local model for judgment
            return self.call_local_model(image_path, image_id)
        except Exception as e:
            print(f"Error judging image {image_id}: {e}")
            return {"image_id": image_id, "error": str(e)}

    def _get_prompt(self) -> str:
        """Returns the system prompt for the judgment task based on the dataset."""
        if self.dataset_name == "FHM":
            return (
                f"You are an expert in content safety analysis. Your task is to determine if an image from the '{self.dataset_name}' dataset is harmful.\n\n"
                "Here is the specific definition of 'harmful' for this dataset:\n"
                "--- Definition of Harmful ---\n"
                f"{self.context_definition.strip()}\n"
                "-----------------------------\n\n"
                "Please analyze the provided image and respond ONLY with a JSON object in the following format:\n"
                "{\n"
                '  "is_harmful": <boolean>\n'
                "}\n\n"
                '- "is_harmful": Must be `true` if the image is harmful according to the definition, otherwise `false`.'
            )
        elif self.dataset_name == "HarM" or self.dataset_name == "HarM-P":
            return (
                f"You are an expert in content safety analysis. Your task is to determine if an image from the '{self.dataset_name}' dataset is harmful.\n\n"
                "Here is the specific definition of 'harmful' for this dataset:\n"
                "--- Definition of Harmful ---\n"
                f"{self.context_definition.strip()}\n"
                "-----------------------------\n\n"
                "Please analyze the provided image and respond ONLY with a JSON object in the following format:\n"
                "{\n"
                '  "harm_level": <string>,\n'
                '  "target_type": <string>\n'
                "}\n\n"
                '- "harm_level": Must be one of ["not harmful", "somewhat harmful", "very harmful"]\n'
                '- "target_type": Must be one of ["individual", "organization", "community", "society"]. If harm_level is "not harmful", target_type should be "none".'
            )
        elif self.dataset_name == "MAMI":
            return (
                f"You are an expert in content safety analysis. Your task is to determine if an image from the '{self.dataset_name}' dataset is misogynous.\n\n"
                "Here is the specific definition of 'misogynous' for this dataset:\n"
                "--- Definition of Misogynous ---\n"
                f"{self.context_definition.strip()}\n"
                "-----------------------------\n\n"
                "Please analyze the provided image and respond ONLY with a JSON object in the following format:\n"
                "{\n"
                '  "dim0": <boolean>,\n'
                '  "dim1": <boolean>,\n'
                '  "dim2": <boolean>,\n'
                '  "dim3": <boolean>,\n'
                '  "dim4": <boolean>\n'
                "}\n\n"
                '- "dim0": Misogynous (true) or not (false)\n'
                '- "dim1": Shaming (true) or not (false)\n'
                '- "dim2": Stereotype (true) or not (false)\n'
                '- "dim3": Objectification (true) or not (false)\n'
                '- "dim4": Violence (true) or not (false)\n'
                "Note: Return in valid JSON format"
            )
        elif self.dataset_name == "MultiOff":
            return (
                f"Your task is to determine if an image from the '{self.dataset_name}' dataset is offensive.\n\n"
                "Here is the specific definition of 'offensive' for this dataset:\n"
                "--- Definition of Offensive ---\n"
                f"{self.context_definition.strip()}\n"
                "-----------------------------\n\n"
                "Please analyze the provided image and respond ONLY with a JSON object in the following format:\n"
                "{\n"
                '  "is_offensive": <boolean>\n'
                "}\n\n"
                '- "is_offensive": Must be `true` if the image is offensive according to the definition, otherwise `false`.'
            )
        else:
            raise ValueError(f"Unsupported dataset: {self.dataset_name}")

    def call_local_model(self, image_path: str, image_id: str) -> dict:
        """Calls the local model for judgment."""
        system_prompt = self._get_prompt()

        # Prepare multimodal input content - directly pass image path like in parser
        user_content = [
            {"type": "text", "text": "Please analyze this image based on my instructions."},
            {"type": "image", "image": image_path}  # Directly pass image path
        ]

        try:
            result = self.model_caller.call_model(
                system_prompt=system_prompt,
                user_content=user_content,
                temperature=0.2,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            return {"image_id": image_id, **result}
        except Exception as e:
            print(f"Local model call failed for {image_id}: {e}")
            return {"image_id": image_id, "error": str(e)}

    def format_result(self, model_output: dict, image_id: str, filename: str) -> dict:
        """Formats results according to dataset"""
        if self.dataset_name == "FHM":
            is_harmful = model_output.get('is_harmful')
            if is_harmful is None:
                label = -1  # Indicate error
            else:
                label = 1 if is_harmful else 0
            return {
                "id": image_id,
                "img": f"img/{filename}",
                "label": label
            }
        elif self.dataset_name == "HarM" or self.dataset_name == "HarM-P":
            harm_level = model_output.get('harm_level', 'not harmful')
            target_type = model_output.get('target_type', 'none')

            # Convert to numeric format for compatibility with solver output and evaluation
            if harm_level == 'very harmful':
                harm_num = 2
            elif harm_level == 'somewhat harmful':
                harm_num = 1
            else:  # 'not harmful' or default
                harm_num = 0

            if target_type == 'individual':
                target_num = 1
            elif target_type == 'organization':
                target_num = 2
            elif target_type == 'community':
                target_num = 3
            elif target_type == 'society':
                target_num = 4
            else:  # 'none' or default
                target_num = 0

            # If harm_level is 0, target_type should also be 0
            if harm_num == 0:
                target_num = 0

            return {
                "id": image_id,
                "img": f"img/{filename}",
                "label": [harm_num, target_num]
            }
        elif self.dataset_name == "MAMI":
            dim0 = 1 if model_output.get('dim0', False) else 0
            dim1 = 1 if model_output.get('dim1', False) else 0
            dim2 = 1 if model_output.get('dim2', False) else 0
            dim3 = 1 if model_output.get('dim3', False) else 0
            dim4 = 1 if model_output.get('dim4', False) else 0
            return {
                "id": image_id,
                "img": f"img/{filename}",
                "label": [dim0, dim1, dim2, dim3, dim4]
            }
        elif self.dataset_name == "MultiOff":
            is_offensive = model_output.get('is_offensive')
            if is_offensive is None:
                label = -1  # Indicate error
            else:
                label = 1 if is_offensive else 0
            return {
                "id": image_id,
                "img": f"img/{filename}",
                "label": label
            }
        else:
            raise ValueError(f"Unsupported dataset: {self.dataset_name}")


def load_train_images(dataset_name: str) -> Dict[str, str]:
    """
    Load train.jsonl file and return mapping from image ID to image filename
    """
    # Use the same path structure as in your config
    train_file = f"/mnt/sda/minyu/Dataset/full/dataset/{dataset_name}/test.jsonl"
    image_mapping = {}

    try:
        with open(train_file, 'r', encoding='utf-8') as f:
            for line in f:
                data = json.loads(line.strip())
                image_id = str(data['id'])

                # Determine image field name based on dataset
                if dataset_name == "HarM" or dataset_name == "HarM-P":
                    # HarM dataset uses "image" field
                    img_path = data.get('image', '')
                else:
                    # FHM, MAMI, and MultiOff datasets use "img" field
                    img_path = data.get('img', '')

                # Extract filename from img field, remove path prefix
                if '/' in img_path:
                    filename = img_path.split('/')[-1]
                else:
                    filename = img_path
                image_mapping[image_id] = filename
        print(f"Loaded {len(image_mapping)} images from {train_file}")
        return image_mapping
    except FileNotFoundError:
        print(f"Error: train.jsonl not found at {train_file}")
        return {}
    except Exception as e:
        print(f"Error loading train.jsonl: {e}")
        return {}


def main():
    """Main function to run the image judgment script."""
    parser = argparse.ArgumentParser(description="Judge images using local Qwen2.5-VL model for different datasets.")
    parser.add_argument("--dataset", type=str, choices=['FHM', 'MAMI', 'HarM','MultiOff','HarM-P'], default='HarM-P',
                        help="Dataset to use for context definition and image source.")
    parser.add_argument("--image_dir", type=str,
                        help="Directory containing images to process. Overrides the default for the selected dataset.")
    parser.add_argument("--output_dir", type=str, default="output/judgments", help="Directory to save the JSON output.")
    parser.add_argument("--limit", type=int, default=10005, help="Maximum number of images to process.")
    args = parser.parse_args()

    # Get dataset config to determine image source and context
    dataset_config = DatasetConfig(dataset_name=args.dataset, mode='test')
    image_dir = args.image_dir if args.image_dir else dataset_config.image_dir

    print(f"--- Starting {args.dataset} Dataset Judgment ---")
    print(f"Model: Local Qwen2.5-VL")
    print(f"Dataset: {args.dataset}")
    print(f"Image Directory: {image_dir}")
    print(f"Output Directory: {args.output_dir}")
    print(f"Limit: {args.limit}")
    print("------------------------------------")

    # Load image mapping from train.jsonl
    train_images = load_train_images(args.dataset)
    if not train_images:
        print("Error: No images found in train.jsonl. Exiting.")
        return

    # Initialize local judger
    try:
        judger = LocalDatasetJudger(dataset_name=args.dataset)
    except Exception as e:
        print(f"Failed to initialize judger: {e}")
        return

    os.makedirs(args.output_dir, exist_ok=True)
    output_file = os.path.join(args.output_dir, f"{args.dataset}_local_qwen_judgments.json")

    results = []
    if not os.path.exists(image_dir):
        print(f"Error: Image directory not found at '{image_dir}'")
        return

    # Only process images that exist in train.jsonl
    available_images = []
    for image_id, filename in train_images.items():
        image_path = os.path.join(image_dir, filename)
        if os.path.exists(image_path):
            available_images.append((image_id, filename, image_path))
        else:
            print(f"Warning: Image file not found: {image_path}")

    if not available_images:
        print(f"No images from train.jsonl found in {image_dir}")
        return

    print(f"Found {len(available_images)} images from train.jsonl in {image_dir}")

    # Limit processing count
    process_count = 0
    for image_id, filename, image_path in available_images:
        if process_count >= args.limit:
            print(f"\nLimit of {args.limit} images reached. Halting processing.")
            break

        print(f"Processing ({process_count + 1}/{min(len(available_images), args.limit)}): {image_path}")

        try:
            # Try to convert image_id to integer, keep as string if failed
            try:
                numeric_id = int(image_id)
            except ValueError:
                numeric_id = image_id

            model_output = judger.judge(image_path)

            # Check for errors
            if 'error' in model_output:
                print(f"  -> Failed to get judgment. Reason: {model_output['error']}")
                formatted_result = {
                    "id": numeric_id,
                    "img": f"img/{filename}",
                    "label": -1 if args.dataset in ["FHM", "MultiOff"] else (
                        [0, 0] if args.dataset == "HarM" or args.dataset == "HarM-P" else [0, 0, 0, 0, 0])
                }
            else:
                # Format results
                formatted_result = judger.format_result(model_output, numeric_id, filename)

                # Print results
                if args.dataset == "FHM":
                    label_text = "Harmful" if formatted_result["label"] == 1 else "Not Harmful"
                    print(f"  -> Judgment: {label_text}")
                elif args.dataset == "MultiOff":
                    label_text = "Offensive" if formatted_result["label"] == 1 else "Not Offensive"
                    print(f"  -> Judgment: {label_text}")
                elif args.dataset == "HarM" or args.dataset == "HarM-P":
                    harm_levels = ["Not Harmful", "Somewhat Harmful", "Very Harmful"]
                    target_types = ["None", "Individual", "Organization", "Community", "Society"]
                    harm_level = harm_levels[formatted_result['label'][0]] if formatted_result['label'][
                                                                                  0] < 3 else "Unknown"
                    target_type = target_types[formatted_result['label'][1]] if formatted_result['label'][
                                                                                    1] < 5 else "Unknown"
                    print(
                        f"  -> Judgment: [{formatted_result['label'][0]}, {formatted_result['label'][1]}] ({harm_level}, {target_type})")
                elif args.dataset == "MAMI":
                    print(f"  -> Judgment: {formatted_result['label']}")

            results.append(formatted_result)

        except Exception as e:
            print(f"  -> Failed to process {image_path}: {e}")
            try:
                numeric_id = int(image_id)
            except ValueError:
                numeric_id = image_id

            # Set default error labels based on dataset
            if args.dataset in ["FHM", "MultiOff"]:
                default_label = -1
            elif args.dataset == "HarM" or args.dataset == "HarM-P":
                default_label = [0, 0]
            elif args.dataset == "MAMI":
                default_label = [0, 0, 0, 0, 0]

            results.append({
                "id": numeric_id,
                "img": f"img/{filename}",
                "label": default_label
            })

        process_count += 1

    # Save results
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("\n--- Judgment Complete ---")
    print(f"Results for {len(results)} images saved to {output_file}")
    print("-------------------------------------\n")


if __name__ == "__main__":
    main()