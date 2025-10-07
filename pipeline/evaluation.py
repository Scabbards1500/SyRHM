import json
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, balanced_accuracy_score, classification_report
import re
import os
import shutil
from typing import Dict, List, Optional, Tuple, Any


class DatasetEvaluator:
    """Unified dataset evaluator"""

    def __init__(self, dataset_base_path: str = None):
        self.dataset_base_path = dataset_base_path or 'D:/tempdataset/Memes/dataset'

    def safe_json_parse(self, json_str: str, default_result: Any = None) -> Any:
        """Safely parse JSON string"""
        if not json_str or not isinstance(json_str, str):
            return default_result

        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Try to fix common JSON issues
            try:
                fixed_json = self._fix_json_format(json_str)
                return json.loads(fixed_json)
            except json.JSONDecodeError:
                # Try to extract key information
                return self._extract_key_info(json_str, default_result)

    def _fix_json_format(self, json_str: str) -> str:
        """Fix JSON format issues"""
        fixed = json_str
        # Fix newline and quote issues
        fixed = re.sub(r'\n(?=[^"]*"[^"]*"[^"]*$)', '\\n', fixed)
        fixed = re.sub(r'\r(?=[^"]*"[^"]*"[^"]*$)', '\\r', fixed)
        fixed = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', fixed)
        fixed = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', fixed)
        return fixed

    def _extract_key_info(self, json_str: str, default_result: Any) -> Any:
        """Extract key information from JSON string"""
        try:
            # Extract label information
            label_match = re.search(r'"label":\s*\[([^\]]+)\]', json_str)
            if label_match:
                label_str = label_match.group(1)
                label_parts = re.findall(r'\d+', label_str)
                if label_parts:
                    return {"label": [int(x) for x in label_parts],
                            "symbolic_solution": ["JSON parsing failed, but label information extracted"]}
            return default_result
        except Exception:
            return default_result

    def load_dataset(self, dataset_name: str, mode: str = 'train') -> Dict:
        """Load original dataset"""
        file_path = f'{self.dataset_base_path}/{dataset_name}/{mode}.jsonl'
        data = {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    item = json.loads(line.strip())
                    data[item['id']] = item
            print(f"Successfully loaded {dataset_name} {mode} dataset with {len(data)} records")
        except FileNotFoundError:
            print(f"Warning: File not found {file_path}")

        return data

    def load_solver_output(self, file_path: str) -> List[Dict]:
        """Load solver output file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Try direct parsing
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Try line-by-line parsing
                return self._parse_line_by_line(content)
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return []
        except Exception as e:
            print(f"Error reading file: {e}")
            return []

    def _parse_line_by_line(self, content: str) -> List[Dict]:
        """Parse JSON content line by line"""
        lines = content.split('\n')
        valid_items = []
        error_count = 0

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            try:
                item = json.loads(line)
                valid_items.append(item)
            except json.JSONDecodeError:
                parsed_item = self.safe_json_parse(line, None)
                if parsed_item:
                    valid_items.append(parsed_item)
                else:
                    error_count += 1
                    print(f"Skipping line {i + 1}, unable to parse: {line[:100]}...")

        print(f"Successfully parsed {len(valid_items)} items, skipped {error_count} items")
        return valid_items

    def calculate_metrics(self, y_true: List, y_pred: List) -> Dict:
        """Calculate evaluation metrics"""
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)

        if len(y_true) == 0:
            return {}

        acc = accuracy_score(y_true, y_pred)

        try:
            tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
            balanced_acc = balanced_accuracy_score(y_true, y_pred)
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            mcc = self._calculate_mcc(tp, tn, fp, fn)

            return {
                "accuracy": acc,
                "balanced_accuracy": balanced_acc,
                "precision": precision,
                "recall": recall,
                "f1_score": f1_score,
                "mcc": mcc,
                "tp": int(tp), "tn": int(tn), "fp": int(fp), "fn": int(fn)
            }
        except ValueError:
            # Handle single class case
            return {"accuracy": acc, "balanced_accuracy": 0, "precision": 0, "recall": 0, "f1_score": 0, "mcc": 0}

    def _calculate_mcc(self, tp: int, tn: int, fp: int, fn: int) -> float:
        """Calculate Matthews Correlation Coefficient"""
        numerator = (tp * tn) - (fp * fn)
        denominator = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        return numerator / denominator if denominator != 0 else 0.0


class HarMLabelConverter:
    """HarM dataset label converter"""

    @staticmethod
    def str_to_num(label_str: List[str]) -> List[int]:
        """Convert HarM string labels to numeric labels"""
        if not isinstance(label_str, list):
            return [0, 0]

        if len(label_str) == 1:
            if label_str[0] == "not harmful":
                return [0, 0]
            elif label_str[0] == "very harmful":
                return [2, 0]
            elif label_str[0] == "somewhat harmful":
                return [1, 0]

        elif len(label_str) == 2:
            harm_level = label_str[0]
            target_type = label_str[1]

            # Convert harm level
            harm_mapping = {"very harmful": 2, "somewhat harmful": 1, "not harmful": 0}
            harm_num = harm_mapping.get(harm_level, 0)

            # Convert target type
            target_mapping = {"individual": 0, "organization": 1, "community": 2, "society": 3}
            target_num = target_mapping.get(target_type, 0)

            return [harm_num, target_num]

        return [0, 0]


class DatasetEvaluationRunner:
    """Dataset evaluation runner"""

    def __init__(self, dataset_base_path: str = None):
        self.evaluator = DatasetEvaluator(dataset_base_path)
        self.label_converter = HarMLabelConverter()

    def evaluate_dataset(self, dataset_name: str, mode: str, model: str, file_path: str = None) -> Dict:
        """Unified dataset evaluation interface"""
        if dataset_name == "FHM":
            return self.evaluate_FHM(mode, model, file_path)
        elif dataset_name in ["HarM", "HarM-P"]:
            return self.evaluate_HarM(dataset_name, mode, model, file_path)
        elif dataset_name == "MultiOff":
            return self.evaluate_MultiOff(mode, model, file_path)
        else:
            print(f"Unsupported dataset: {dataset_name}")
            return {}

    def evaluate_FHM(self, mode: str, model: str, file_path: str = None) -> Dict:
        """Evaluate FHM dataset"""
        original_data = self.evaluator.load_dataset('FHM', 'test_with_label')

        if file_path is None:
            file_path = self._get_default_path('FHM', mode, model)

        solver_data = self.evaluator.load_solver_output(file_path)
        if not solver_data:
            return {}

        y_true, y_pred = self._prepare_FHM_data(solver_data, original_data)
        metrics = self.evaluator.calculate_metrics(y_true, y_pred)

        self._print_results("FHM Dataset Evaluation Results", metrics)
        return {"total_count": len(y_true), **metrics}

    def evaluate_HarM(self, dataset_name: str, mode: str, model: str, file_path: str = None) -> Dict:
        """Evaluate HarM dataset"""
        original_data = self.evaluator.load_dataset(dataset_name, 'test')

        if file_path is None:
            file_path = self._get_default_path(dataset_name, mode, model)

        solver_data = self.evaluator.load_solver_output(file_path)
        if not solver_data:
            return {}

        # Prepare evaluation data for three tasks
        binary_data = self._prepare_binary_data(solver_data, original_data)
        harm_level_data = self._prepare_harm_level_data(solver_data, original_data)
        target_type_data = self._prepare_target_type_data(solver_data, original_data)

        # Calculate metrics
        binary_metrics = self.evaluator.calculate_metrics(*binary_data)
        harm_level_metrics = self._calculate_multiclass_metrics(*harm_level_data)
        target_type_metrics = self._calculate_multiclass_metrics(*target_type_data) if target_type_data[0] else {}

        self._print_harM_results(dataset_name, binary_metrics, harm_level_metrics, target_type_metrics)

        return {
            "total_count": len(binary_data[0]),
            "binary_classification": binary_metrics,
            "harm_level_classification": harm_level_metrics,
            "target_type_classification": target_type_metrics
        }

    def evaluate_MultiOff(self, mode: str, model: str, file_path: str = None) -> Dict:
        """Evaluate MultiOff dataset"""
        original_data = self.evaluator.load_dataset('MultiOff', 'test')

        if file_path is None:
            file_path = self._get_default_path('MultiOff', mode, model)

        solver_data = self.evaluator.load_solver_output(file_path)
        if not solver_data:
            return {}

        y_true, y_pred = self._prepare_MultiOff_data(solver_data, original_data)
        metrics = self.evaluator.calculate_metrics(y_true, y_pred)

        self._print_results("MultiOff Dataset Evaluation Results", metrics)
        return {"total_count": len(y_true), **metrics}

    def _get_default_path(self, dataset_name: str, mode: str, model: str) -> str:
        """Get default file path"""
        if mode == "judgments":
            return f'../output/{mode}/{dataset_name}_{model}_{mode}.json'
        elif mode == "SymbolEvolver":
            return f'../output/{dataset_name}/{dataset_name}_solver_output.json'
        else:
            raise ValueError("Unsupported mode")

    def _prepare_FHM_data(self, solver_data: List[Dict], original_data: Dict) -> Tuple[List, List]:
        """Prepare FHM evaluation data"""
        y_true, y_pred = [], []

        for item in solver_data:
            meme_id = str(item['id'])
            if len(meme_id) == 4:
                meme_id = meme_id.zfill(5)

            if meme_id in original_data:
                y_true.append(original_data[meme_id]['label'])
                y_pred.append(int(item['label']))

        return y_true, y_pred

    def _prepare_binary_data(self, solver_data: List[Dict], original_data: Dict) -> Tuple[List, List]:
        """Prepare binary classification evaluation data"""
        y_true, y_pred = [], []

        for item in solver_data:
            meme_id = str(item['id'])
            if meme_id in original_data:
                ground_truth_num = self.label_converter.str_to_num(original_data[meme_id]['labels'])
                predicted_num = self._parse_predicted_label(item['label'])

                y_true.append(1 if ground_truth_num[0] > 0 else 0)
                y_pred.append(1 if predicted_num[0] > 0 else 0)

        return y_true, y_pred

    def _prepare_harm_level_data(self, solver_data: List[Dict], original_data: Dict) -> Tuple[List, List]:
        """Prepare harm level evaluation data"""
        y_true, y_pred = [], []

        for item in solver_data:
            meme_id = str(item['id'])
            if meme_id in original_data:
                ground_truth_num = self.label_converter.str_to_num(original_data[meme_id]['labels'])
                predicted_num = self._parse_predicted_label(item['label'])

                y_true.append(ground_truth_num[0])
                y_pred.append(predicted_num[0])

        return y_true, y_pred

    def _prepare_target_type_data(self, solver_data: List[Dict], original_data: Dict) -> Tuple[List, List]:
        """Prepare target type evaluation data (harmful cases only)"""
        y_true, y_pred = [], []

        for item in solver_data:
            meme_id = str(item['id'])
            if meme_id in original_data:
                ground_truth_num = self.label_converter.str_to_num(original_data[meme_id]['labels'])
                predicted_num = self._parse_predicted_label(item['label'])

                if ground_truth_num[0] > 0:  # Only consider harmful cases
                    y_true.append(ground_truth_num[1])
                    y_pred.append(predicted_num[1])

        return y_true, y_pred

    def _prepare_MultiOff_data(self, solver_data: List[Dict], original_data: Dict) -> Tuple[List, List]:
        """Prepare MultiOff evaluation data"""
        y_true, y_pred = [], []

        for item in solver_data:
            meme_id = str(item['id'])
            if meme_id in original_data:
                ground_truth = original_data[meme_id]['label']
                if isinstance(ground_truth, (int, float)) and ground_truth in [0, 1]:
                    y_true.append(int(ground_truth))
                    y_pred.append(int(item['label']))

        return y_true, y_pred

    def _parse_predicted_label(self, predicted_raw: Any) -> List[int]:
        """Parse predicted label"""
        if isinstance(predicted_raw, int):
            return [predicted_raw, 0]
        elif isinstance(predicted_raw, list):
            return predicted_raw
        else:
            return [0, 0]

    def _calculate_multiclass_metrics(self, y_true: List, y_pred: List) -> Dict:
        """Calculate multiclass metrics"""
        if not y_true:
            return {}

        y_true = np.array(y_true)
        y_pred = np.array(y_pred)

        acc = accuracy_score(y_true, y_pred)
        report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
        cm = confusion_matrix(y_true, y_pred)

        return {
            "accuracy": acc,
            "macro_f1": report['macro avg']['f1-score'],
            "macro_precision": report['macro avg']['precision'],
            "macro_recall": report['macro avg']['recall'],
            "confusion_matrix": cm.tolist()
        }

    def _print_results(self, title: str, metrics: Dict):
        """Print evaluation results"""
        print(f"\n=== {title} ===")
        for key, value in metrics.items():
            if key not in ['tp', 'tn', 'fp', 'fn'] and isinstance(value, float):
                print(f"{key.upper()}: {value * 100:.2f}%")
            elif key in ['tp', 'tn', 'fp', 'fn']:
                print(f"{key.upper()}: {value}")

    def _print_harM_results(self, dataset_name: str, binary_metrics: Dict, harm_level_metrics: Dict,
                            target_type_metrics: Dict):
        """Print HarM evaluation results"""
        print(f"\n=== {dataset_name} Dataset Evaluation Results ===")

        print(f"\n--- Task 1: Harmful or Not (Binary) ---")
        self._print_results("", binary_metrics)

        print(f"\n--- Task 2: Harmfulness Level (3-class) ---")
        self._print_results("", harm_level_metrics)

        print(f"\n--- Task 3: Target Type (4-class, for harmful cases only) ---")
        if target_type_metrics:
            self._print_results("", target_type_metrics)
        else:
            print("No harmful cases found, cannot evaluate target type.")


def save_error_images(dataset_name: str, solver_file_path: str, img_base_path: str,
                      dataset_base_path: str, error_type: str = "all") -> List[Dict]:
    """Save error images"""
    evaluator = DatasetEvaluator(dataset_base_path)

    # Load data
    if dataset_name == 'FHM':
        original_data = evaluator.load_dataset('FHM', 'test_with_label')
    else:
        original_data = evaluator.load_dataset(dataset_name, 'test')

    solver_data = evaluator.load_solver_output(solver_file_path)

    if not solver_data or not original_data:
        return []

    # Find error cases
    errors = []
    for item in solver_data:
        meme_id = str(item['id'])
        if meme_id in original_data:
            if dataset_name in ['HarM', 'HarM-P']:
                # Special handling for HarM dataset
                ground_truth_str = original_data[meme_id]['labels']
                ground_truth_num = HarMLabelConverter.str_to_num(ground_truth_str)
                predicted_num = item['label'] if isinstance(item['label'], list) else [item['label'], 0]

                if predicted_num[0] != ground_truth_num[0]:
                    errors.append({
                        'id': meme_id,
                        'ground_truth': ground_truth_num,
                        'predicted': predicted_num,
                        'img_path': original_data[meme_id]['img']
                    })
            else:
                # Other datasets
                if item['label'] != original_data[meme_id]['label']:
                    errors.append({
                        'id': meme_id,
                        'ground_truth': original_data[meme_id]['label'],
                        'predicted': item['label'],
                        'img_path': original_data[meme_id]['img']
                    })

    # Save images
    output_dir = f'{img_base_path}/false_img_{error_type}'
    os.makedirs(output_dir, exist_ok=True)

    error_info = []
    for error in errors:
        meme_id = error['id']
        source_img_path = f"{img_base_path}/{error['img_path']}"
        _, ext = os.path.splitext(error['img_path'])
        target_img_path = f"{output_dir}/{meme_id}{ext}"

        try:
            if os.path.exists(source_img_path):
                shutil.copy2(source_img_path, target_img_path)
                error_info.append(error)
        except Exception as e:
            print(f"Error saving image {meme_id}: {e}")

    # Save error information
    error_info_file = f"{output_dir}/errors.json"
    with open(error_info_file, 'w', encoding='utf-8') as f:
        json.dump(error_info, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(error_info)} error images to {output_dir}")
    return error_info


# Simplified configuration and usage example
if __name__ == "__main__":
    # Configuration
    DATASET_BASE_PATH = "/mnt/sda/minyu/Dataset/full/dataset"
    BASE_OUTPUT_PATH = "../output"

    # Create evaluator
    runner = DatasetEvaluationRunner(DATASET_BASE_PATH)

    # Evaluate datasets
    datasets_to_evaluate = [
        ("FHM", "SymbolEvolver", "qwen"),
        ("HarM", "SymbolEvolver", "qwen"),
        ("HarM-P", "SymbolEvolver", "qwen"),
        ("MultiOff", "SymbolEvolver", "qwen")
    ]

    for dataset_name, mode, model in datasets_to_evaluate:
        print(f"\n{'=' * 50}")
        print(f"Evaluating {dataset_name} dataset")
        print(f"{'=' * 50}")

        result = runner.evaluate_dataset(dataset_name, mode, model)

        # Optional: save error images
        # save_error_images(dataset_name, f"{BASE_OUTPUT_PATH}/{dataset_name}/{dataset_name}_solver_output.json",
        #                  f"{DATASET_BASE_PATH}/{dataset_name}/img", DATASET_BASE_PATH)