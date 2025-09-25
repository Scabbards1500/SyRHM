import json
# from config import Config, DatasetConfig
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, multilabel_confusion_matrix, balanced_accuracy_score
import re
import os
import shutil


def safe_json_parse(json_str, default_result=None):
    """
    安全解析JSON字符串，处理各种格式错误

    Args:
        json_str: 要解析的JSON字符串
        default_result: 解析失败时的默认返回值

    Returns:
        解析后的JSON对象，如果解析失败返回default_result
    """
    if not json_str or not isinstance(json_str, str):
        return default_result

    try:
        # 首先尝试直接解析
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")

        # 尝试修复常见的JSON格式问题
        try:
            # 修复1: 处理未转义的换行符和引号
            fixed_json = json_str

            # 修复换行符问题
            fixed_json = re.sub(r'\n(?=[^"]*"[^"]*"[^"]*$)', '\\n', fixed_json)
            fixed_json = re.sub(r'\r(?=[^"]*"[^"]*"[^"]*$)', '\\r', fixed_json)

            # 修复引号问题 - 在字符串内部的双引号前加转义
            fixed_json = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', fixed_json)

            # 修复无效的转义字符
            fixed_json = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', fixed_json)

            # 尝试解析修复后的JSON
            return json.loads(fixed_json)

        except json.JSONDecodeError as e2:
            print(f"修复后仍然无法解析JSON: {e2}")

            # 尝试提取关键信息
            try:
                # 提取label信息
                label_match = re.search(r'"label":\s*\[([^\]]+)\]', json_str)
                if label_match:
                    label_str = label_match.group(1)
                    # 解析label数组
                    label_parts = re.findall(r'\d+', label_str)
                    if label_parts:
                        label = [int(x) for x in label_parts]
                        return {"label": label, "symbolic_solution": ["JSON解析失败，但提取到label信息"]}

                # 如果无法提取label，返回默认值
                return default_result

            except Exception as e3:
                print(f"提取关键信息失败: {e3}")
                return default_result


def clean_json_string(json_str):
    """
    清理JSON字符串中的问题字符

    Args:
        json_str: 原始JSON字符串

    Returns:
        清理后的JSON字符串
    """
    if not json_str:
        return json_str

    # 移除可能导致问题的字符
    cleaned = json_str

    # 移除控制字符（除了换行符和制表符）
    cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', cleaned)

    # 修复常见的转义问题
    cleaned = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', cleaned)

    # 确保字符串内的引号正确转义
    cleaned = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', cleaned)

    return cleaned


def calculate_balanced_accuracy(y_true, y_pred):
    """计算Balanced Accuracy分数"""
    try:
        return balanced_accuracy_score(y_true, y_pred)
    except:
        return 0.0


def calculate_mcc(tp, tn, fp, fn):
    """计算Matthews Correlation Coefficient (MCC)"""
    numerator = (tp * tn) - (fp * fn)
    denominator = np.sqrt(
        (tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)
    )
    if denominator == 0:
        return 0.0  # 避免除以零
    return numerator / denominator


def convert_harM_str_to_num(label_str):
    """
    将HarM数据集的字符串标签转换为数字标签
    根据HarM_solver_prompt.py中的规则：
    - Very Harmful (label=2): FOL shows severe harm (explicit hate, violence incitement)
    - Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold
    - Not Harmful (label=0): Does NOT constitute harmful content

    Target Type (only when harmful):
    - Individual (label=1): targets specific person/small group
    - Organization (label=2): targets company/institution/political party
    - Community (label=3): targets specific community/group
    - Society (label=4): targets broad social group/nation/ethnicity

    Note: If harm level is 0 (Not Harmful), output only [0,0]. If harm level is 1 or 2, output [harm_level, target_type].
    """
    if isinstance(label_str, list):
        if len(label_str) == 1:
            # 只有一个标签，表示not harmful
            if label_str[0] == "not harmful":
                return [0, 0]
            else:
                # 只有一个标签但不是not harmful，可能是harmful但没有指定target type
                if label_str[0] == "very harmful":
                    return [2, 0]  # 默认target type为0
                elif label_str[0] == "somewhat harmful":
                    return [1, 0]  # 默认target type为0
        elif len(label_str) == 2:
            # 有两个标签，第一个是harm level，第二个是target type
            harm_level = label_str[0]
            target_type = label_str[1]

            # 转换harm level
            if harm_level == "very harmful":
                harm_num = 2
            elif harm_level == "somewhat harmful":
                harm_num = 1
            elif harm_level == "not harmful":
                harm_num = 0
            else:
                harm_num = 0  # 默认值

            # 转换target type
            if target_type == "individual":
                target_num = 0
            elif target_type == "organization":
                target_num = 1
            elif target_type == "community":
                target_num = 2
            elif target_type == "society":
                target_num = 3
            else:
                target_num = 0  # 默认值

            return [harm_num, target_num]

    # 如果输入不是预期的格式，返回默认值
    return [0, 0]


def load_original_dataset(dataset_name, mode='train', dataset_base_path=None):
    """
    加载原始数据集（train.jsonl或test.jsonl）

    Args:
        dataset_name: 数据集名称
        mode: 模式 ('train', 'test', 'test_with_label')
        dataset_base_path: 数据集基础路径，如果为None则使用默认路径
    """
    if dataset_base_path is None:
        dataset_base_path = 'D:/tempdataset/Memes/dataset'

    file_path = f'{dataset_base_path}/{dataset_name}/{mode}.jsonl'
    print(file_path)
    data = {}

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                item = json.loads(line.strip())
                data[item['id']] = item
        print(f"成功加载 {dataset_name} {mode} 数据集，共 {len(data)} 条记录")
    except FileNotFoundError:
        print(f"警告: 未找到文件 {file_path}")

    return data


def load_solver_output_with_error_handling(file_path):
    """
    加载solver输出文件，处理JSON解析错误

    Args:
        file_path: solver输出文件路径

    Returns:
        解析后的数据列表，包含错误处理
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 尝试直接解析
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")

            # 尝试清理和修复JSON
            cleaned_content = clean_json_string(content)

            try:
                return json.loads(cleaned_content)
            except json.JSONDecodeError as e2:
                print(f"清理后仍然无法解析: {e2}")

                # 尝试逐行解析，跳过有问题的条目
                lines = content.split('\n')
                valid_items = []
                error_count = 0

                for i, line in enumerate(lines):
                    line = line.strip()
                    if not line:
                        continue

                    # 尝试解析单行JSON
                    try:
                        item = json.loads(line)
                        valid_items.append(item)
                    except json.JSONDecodeError:
                        # 尝试使用安全解析
                        parsed_item = safe_json_parse(line, None)
                        if parsed_item:
                            valid_items.append(parsed_item)
                        else:
                            error_count += 1
                            print(f"跳过第{i + 1}行，无法解析: {line[:100]}...")

                print(f"成功解析 {len(valid_items)} 项，跳过 {error_count} 项")
                return valid_items

    except FileNotFoundError:
        print(f"文件未找到: {file_path}")
        return []
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return []


def extract_label_from_text(text):
    """
    从文本中提取label信息

    Args:
        text: 包含label信息的文本

    Returns:
        提取到的label，如果无法提取返回None
    """
    try:
        # 尝试提取label数组
        label_match = re.search(r'"label":\s*\[([^\]]+)\]', text)
        if label_match:
            label_str = label_match.group(1)
            # 解析label数组
            label_parts = re.findall(r'\d+', label_str)
            if label_parts:
                return [int(x) for x in label_parts]

        # 尝试提取单个label
        label_match = re.search(r'"label":\s*(\d+)', text)
        if label_match:
            return [int(label_match.group(1))]

        return None
    except Exception as e:
        print(f"提取label失败: {e}")
        return None


def evaluate_FHM(mode: str, model="qwen", file_path=None, dataset_base_path=None):
    """
    使用原始数据集作为ground truth评估FHM数据集

    Args:
        mode: 评估模式 ("judgments" 或 "SymbolEvolver")
        model: 模型名称
        file_path: solver输出文件路径
        dataset_base_path: 数据集基础路径
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('FHM', 'test_with_label', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if file_path is None:
        if mode == "judgments":
            file_path = r'D:\PythonProject\SymbolEvolver_final\output\judgments\FHM_qwen_judgments_simple_dataset_definition.json'
        elif mode == "SymbolEvolver":
            file_path = f'../output/FHM/old/FHM_solver_output.json'
        else:
            print("wrong mode")
            return

    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)

    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    y_true = []
    y_pred = []

    print("开始评估FHM数据集（使用原始数据集作为ground truth）...")

    for item in solver_data:
        meme_id = item['id']
        predicted_label = int(item['label'])
        # print(meme_id)
        # 从原始数据集中获取真实标签
        # print(original_data)
        meme_id = str(meme_id)
        print(meme_id)
        if len(meme_id) == 4: meme_id = meme_id.zfill(5)
        if meme_id in original_data:
            # print(original_data)
            ground_truth_label = original_data[meme_id]['label']
            # if ground_truth_label != predicted_label:
            #     print(meme_id)
            y_true.append(ground_truth_label)
            y_pred.append(predicted_label)
        else:
            print(f"警告: 未找到meme {meme_id} 在原始数据集中的记录")
            print(len(meme_id))
            continue

    # 转换为numpy数组
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    # 使用sklearn计算指标
    acc = accuracy_score(y_true, y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    balanced_acc = calculate_balanced_accuracy(y_true, y_pred)

    # 计算其他指标
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    mcc = calculate_mcc(tp, tn, fp, fn)

    # 输出结果
    print(f"\n=== FHM数据集评估结果 ===")
    print(f"ACC: {acc * 100:.2f}%")
    print(f"MCC: {mcc * 100:.2f}%")
    print(f"BACC: {balanced_acc * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1-Score: {f1_score * 100:.2f}%")
    print(f"TP: {int(tp)}, FP: {int(fp)}")
    print(f"FN: {int(fn)}, TN: {int(tn)}")

    return {
        "total_count": len(y_true),
        "accuracy": acc,
        "balanced_accuracy": balanced_acc,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "mcc": mcc,
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn)
    }


def evaluate_HarM(mode: str, model="openai", file_path=None, dataset_base_path=None):
    """
    使用原始数据集作为ground truth评估HarM数据集

    Args:
        mode: 评估模式 ("judgments" 或 "SymbolEvolver")
        model: 模型名称
        file_path: solver输出文件路径
        dataset_base_path: 数据集基础路径
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('HarM', 'test', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if file_path is None:
        if mode == "judgments":
            file_path = f'../output/{mode}/HarM_{model}_{mode}.json'
        elif mode == "SymbolEvolver":
            file_path = f'../output/HarM/HarM_solver_output_14b.json'
        else:
            print("wrong mode")
            return

    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)

    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    # Task 1: Binary classification (harmful vs not harmful)
    y_true_binary = []
    y_pred_binary = []

    # Task 2: 3-class classification (0, 1, 2) for harm level
    y_true_harm_level = []
    y_pred_harm_level = []

    # Task 3: Multi-class classification for target type (only for harmful cases)
    y_true_target_type = []
    y_pred_target_type = []

    print("开始评估HarM数据集（使用原始数据集作为ground truth）...")

    for item in solver_data:
        meme_id = item['id']
        predicted_raw = item['label']

        # 将整数ID转换为字符串格式以匹配原始数据集
        if isinstance(meme_id, int):
            meme_id = str(meme_id)

        # 从原始数据集中获取真实标签
        if meme_id in original_data:
            ground_truth_str = original_data[meme_id]['labels']  # HarM使用'labels'字段
            ground_truth_num = convert_harM_str_to_num(ground_truth_str)
        else:
            print(f"警告: 未找到meme {meme_id} 在原始数据集中的记录")
            continue

        # 处理预测标签格式：可能是单个整数或数组
        if isinstance(predicted_raw, int):
            # 如果是单个整数，转换为数组格式 [harm_level, 0]
            predicted_num = [predicted_raw, 0]
        elif isinstance(predicted_raw, list):
            # 如果已经是数组格式，直接使用
            predicted_num = predicted_raw
        else:
            print(f"警告: meme {meme_id} 的预测标签格式异常: {predicted_raw}")
            continue

        # Task 1: Binary classification (harmful vs not harmful)
        y_true_binary.append(1 if ground_truth_num[0] > 0 else 0)
        y_pred_binary.append(1 if predicted_num[0] > 0 else 0)

        # Task 2: 3-class classification (0, 1, 2)
        y_true_harm_level.append(ground_truth_num[0])
        y_pred_harm_level.append(predicted_num[0])

        # Task 3: Target type classification (only for harmful cases)
        if ground_truth_num[0] > 0:  # Only consider harmful cases for target type
            y_true_target_type.append(ground_truth_num[1])
            y_pred_target_type.append(predicted_num[1])

    # 转换为numpy数组
    y_true_binary = np.array(y_true_binary)
    y_pred_binary = np.array(y_pred_binary)
    y_true_harm_level = np.array(y_true_harm_level)
    y_pred_harm_level = np.array(y_pred_harm_level)
    y_true_target_type = np.array(y_true_target_type)
    y_pred_target_type = np.array(y_pred_target_type)

    # Task 1: Binary classification metrics
    binary_acc = accuracy_score(y_true_binary, y_pred_binary)
    binary_tn, binary_fp, binary_fn, binary_tp = confusion_matrix(y_true_binary, y_pred_binary).ravel()
    binary_balanced_acc = calculate_balanced_accuracy(y_true_binary, y_pred_binary)

    binary_precision = binary_tp / (binary_tp + binary_fp) if (binary_tp + binary_fp) > 0 else 0
    binary_recall = binary_tp / (binary_tp + binary_fn) if (binary_tp + binary_fn) > 0 else 0
    binary_f1 = 2 * (binary_precision * binary_recall) / (binary_precision + binary_recall) if (
                                                                                                       binary_precision + binary_recall) > 0 else 0
    binary_mcc = calculate_mcc(binary_tp, binary_tn, binary_fp, binary_fn)

    # Task 2: Harmfulness Level (3-class) metrics
    harm_level_acc = accuracy_score(y_true_harm_level, y_pred_harm_level)
    harm_level_cm = confusion_matrix(y_true_harm_level, y_pred_harm_level)

    from sklearn.metrics import classification_report
    harm_level_report = classification_report(y_true_harm_level, y_pred_harm_level, output_dict=True, zero_division=0)

    harm_level_macro_f1 = harm_level_report['macro avg']['f1-score']
    harm_level_macro_precision = harm_level_report['macro avg']['precision']
    harm_level_macro_recall = harm_level_report['macro avg']['recall']

    # Task 3: Target Type classification metrics
    target_type_acc = 0.0
    target_type_macro_f1 = 0.0
    target_type_macro_precision = 0.0
    target_type_macro_recall = 0.0
    target_type_cm = []

    if len(y_true_target_type) > 0:
        target_type_acc = accuracy_score(y_true_target_type, y_pred_target_type)
        target_type_cm = confusion_matrix(y_true_target_type, y_pred_target_type)
        target_type_report = classification_report(y_true_target_type, y_pred_target_type, output_dict=True,
                                                   zero_division=0)
        target_type_macro_f1 = target_type_report['macro avg']['f1-score']
        target_type_macro_precision = target_type_report['macro avg']['precision']
        target_type_macro_recall = target_type_report['macro avg']['recall']

    # 输出结果
    print(f"\n=== HarM数据集评估结果 ===")
    print(f"\n--- Task 1: Harmful or Not (Binary) ---")
    print(f"ACC: {binary_acc * 100:.2f}%")
    print(f"BACC: {binary_balanced_acc * 100:.2f}%")
    print(f"MCC: {binary_mcc * 100:.2f}%")
    print(f"Precision: {binary_precision * 100:.2f}%")
    print(f"Recall: {binary_recall * 100:.2f}%")
    print(f"F1: {binary_f1 * 100:.2f}%")
    print(f"Binary Confusion Matrix:")
    print(f"  TN: {int(binary_tn)}, FP: {int(binary_fp)}")
    print(f"  FN: {int(binary_fn)}, TP: {int(binary_tp)}")

    print(f"\n--- Task 2: Harmfulness Level (3-class) ---")
    print(f"ACC: {harm_level_acc * 100:.2f}%")
    print(f"Macro-F1: {harm_level_macro_f1 * 100:.2f}%")
    print(f"Macro-Precision: {harm_level_macro_precision * 100:.2f}%")
    print(f"Macro-Recall: {harm_level_macro_recall * 100:.2f}%")
    print(f"3-Class Confusion Matrix:")
    print(harm_level_cm)

    print(f"\n--- Task 3: Target Type (4-class, for harmful cases only) ---")
    if len(y_true_target_type) > 0:
        print(f"ACC: {target_type_acc * 100:.2f}%")
        print(f"Macro-F1: {target_type_macro_f1 * 100:.2f}%")
        print(f"Macro-Precision: {target_type_macro_precision * 100:.2f}%")
        print(f"Macro-Recall: {target_type_macro_recall * 100:.2f}%")
        print(f"Target Type Confusion Matrix:")
        print(target_type_cm)
    else:
        print("没有有害案例，无法评估目标类型。")

    return {
        "total_count": len(y_true_binary),
        "binary_classification": {
            "accuracy": binary_acc,
            "balanced_accuracy": binary_balanced_acc,
            "f1": binary_f1,
            "precision": binary_precision,
            "recall": binary_recall,
            "mcc": binary_mcc,
            "tp": int(binary_tp),
            "tn": int(binary_tn),
            "fp": int(binary_fp),
            "fn": int(binary_fn)
        },
        "harm_level_classification": {
            "accuracy": harm_level_acc,
            "macro_f1": harm_level_macro_f1,
            "macro_precision": harm_level_macro_precision,
            "macro_recall": harm_level_macro_recall,
            "confusion_matrix": harm_level_cm.tolist()
        },
        "target_type_classification": {
            "accuracy": target_type_acc,
            "macro_f1": target_type_macro_f1,
            "macro_precision": target_type_macro_precision,
            "macro_recall": target_type_macro_recall,
            "confusion_matrix": target_type_cm.tolist()
        }
    }


def evaluate_HarM_P(mode: str, model="openai", file_path=None, dataset_base_path=None):
    """
    使用原始数据集作为ground truth评估HarM-P数据集

    Args:
        mode: 评估模式 ("judgments" 或 "SymbolEvolver")
        model: 模型名称
        file_path: solver输出文件路径
        dataset_base_path: 数据集基础路径
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('HarM-P', 'test', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if file_path is None:
        if mode == "judgments":
            file_path = f'../output/{mode}/HarM-P_{model}_{mode}.json'
        elif mode == "SymbolEvolver":
            file_path = f'../output/HarM/HarM-P_solver_output.json'
        else:
            print("wrong mode")
            return

    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)

    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    # Task 1: Binary classification (harmful vs not harmful)
    y_true_binary = []
    y_pred_binary = []

    # Task 2: 3-class classification (0, 1, 2) for harm level
    y_true_harm_level = []
    y_pred_harm_level = []

    # Task 3: Multi-class classification for target type (only for harmful cases)
    y_true_target_type = []
    y_pred_target_type = []

    print("开始评估HarM-P数据集（使用原始数据集作为ground truth）...")

    for item in solver_data:
        meme_id = item['id']
        print(meme_id)
        predicted_raw = item['label']

        # 将整数ID转换为字符串格式以匹配原始数据集
        if isinstance(meme_id, int):
            meme_id = str(meme_id)

        # 从原始数据集中获取真实标签
        if meme_id in original_data:
            ground_truth_str = original_data[meme_id]['labels']  # HarM使用'labels'字段
            ground_truth_num = convert_harM_str_to_num(ground_truth_str)
        else:
            print(f"警告: 未找到meme {meme_id} 在原始数据集中的记录")
            continue

        # 处理预测标签格式：可能是单个整数或数组
        if isinstance(predicted_raw, int):
            # 如果是单个整数，转换为数组格式 [harm_level, 0]
            predicted_num = [predicted_raw, 0]
        elif isinstance(predicted_raw, list):
            # 如果已经是数组格式，直接使用
            predicted_num = predicted_raw
        else:
            print(f"警告: meme {meme_id} 的预测标签格式异常: {predicted_raw}")
            continue

        # Task 1: Binary classification (harmful vs not harmful)
        y_true_binary.append(1 if ground_truth_num[0] > 0 else 0)
        y_pred_binary.append(1 if predicted_num[0] > 0 else 0)

        # Task 2: 3-class classification (0, 1, 2)
        y_true_harm_level.append(ground_truth_num[0])
        y_pred_harm_level.append(predicted_num[0])

        # Task 3: Target type classification (only for harmful cases)
        if ground_truth_num[0] > 0:  # Only consider harmful cases for target type
            y_true_target_type.append(ground_truth_num[1])
            y_pred_target_type.append(predicted_num[1])

    # 转换为numpy数组
    y_true_binary = np.array(y_true_binary)
    y_pred_binary = np.array(y_pred_binary)
    y_true_harm_level = np.array(y_true_harm_level)
    y_pred_harm_level = np.array(y_pred_harm_level)
    y_true_target_type = np.array(y_true_target_type)
    y_pred_target_type = np.array(y_pred_target_type)

    # Task 1: Binary classification metrics
    binary_acc = accuracy_score(y_true_binary, y_pred_binary)
    binary_tn, binary_fp, binary_fn, binary_tp = confusion_matrix(y_true_binary, y_pred_binary).ravel()
    binary_balanced_acc = calculate_balanced_accuracy(y_true_binary, y_pred_binary)

    binary_precision = binary_tp / (binary_tp + binary_fp) if (binary_tp + binary_fp) > 0 else 0
    binary_recall = binary_tp / (binary_tp + binary_fn) if (binary_tp + binary_fn) > 0 else 0
    binary_f1 = 2 * (binary_precision * binary_recall) / (binary_precision + binary_recall) if (
                                                                                                       binary_precision + binary_recall) > 0 else 0
    binary_mcc = calculate_mcc(binary_tp, binary_tn, binary_fp, binary_fn)

    # Task 2: Harmfulness Level (3-class) metrics
    harm_level_acc = accuracy_score(y_true_harm_level, y_pred_harm_level)
    harm_level_cm = confusion_matrix(y_true_harm_level, y_pred_harm_level)

    from sklearn.metrics import classification_report
    harm_level_report = classification_report(y_true_harm_level, y_pred_harm_level, output_dict=True, zero_division=0)

    harm_level_macro_f1 = harm_level_report['macro avg']['f1-score']
    harm_level_macro_precision = harm_level_report['macro avg']['precision']
    harm_level_macro_recall = harm_level_report['macro avg']['recall']

    # Task 3: Target Type classification metrics
    target_type_acc = 0.0
    target_type_macro_f1 = 0.0
    target_type_macro_precision = 0.0
    target_type_macro_recall = 0.0
    target_type_cm = []

    if len(y_true_target_type) > 0:
        target_type_acc = accuracy_score(y_true_target_type, y_pred_target_type)
        target_type_cm = confusion_matrix(y_true_target_type, y_pred_target_type)
        target_type_report = classification_report(y_true_target_type, y_pred_target_type, output_dict=True,
                                                   zero_division=0)
        target_type_macro_f1 = target_type_report['macro avg']['f1-score']
        target_type_macro_precision = target_type_report['macro avg']['precision']
        target_type_macro_recall = target_type_report['macro avg']['recall']

    # 输出结果
    print(f"\n=== HarM-P数据集评估结果 ===")
    print(f"\n--- Task 1: Harmful or Not (Binary) ---")
    print(f"ACC: {binary_acc * 100:.2f}%")
    print(f"BACC: {binary_balanced_acc * 100:.2f}%")
    print(f"MCC: {binary_mcc * 100:.2f}%")
    print(f"Precision: {binary_precision * 100:.2f}%")
    print(f"Recall: {binary_recall * 100:.2f}%")
    print(f"F1: {binary_f1 * 100:.2f}%")
    print(f"Binary Confusion Matrix:")
    print(f"  TN: {int(binary_tn)}, FP: {int(binary_fp)}")
    print(f"  FN: {int(binary_fn)}, TP: {int(binary_tp)}")

    print(f"\n--- Task 2: Harmfulness Level (3-class) ---")
    print(f"ACC: {harm_level_acc * 100:.2f}%")
    print(f"Macro-F1: {harm_level_macro_f1 * 100:.2f}%")
    print(f"Macro-Precision: {harm_level_macro_precision * 100:.2f}%")
    print(f"Macro-Recall: {harm_level_macro_recall * 100:.2f}%")
    print(f"3-Class Confusion Matrix:")
    print(harm_level_cm)

    print(f"\n--- Task 3: Target Type (4-class, for harmful cases only) ---")
    if len(y_true_target_type) > 0:
        print(f"ACC: {target_type_acc * 100:.2f}%")
        print(f"Macro-F1: {target_type_macro_f1 * 100:.2f}%")
        print(f"Macro-Precision: {target_type_macro_precision * 100:.2f}%")
        print(f"Macro-Recall: {target_type_macro_recall * 100:.2f}%")
        print(f"Target Type Confusion Matrix:")
        print(target_type_cm)
    else:
        print("没有有害案例，无法评估目标类型。")

    return {
        "total_count": len(y_true_binary),
        "binary_classification": {
            "accuracy": binary_acc,
            "balanced_accuracy": binary_balanced_acc,
            "f1": binary_f1,
            "precision": binary_precision,
            "recall": binary_recall,
            "mcc": binary_mcc,
            "tp": int(binary_tp),
            "tn": int(binary_tn),
            "fp": int(binary_fp),
            "fn": int(binary_fn)
        },
        "harm_level_classification": {
            "accuracy": harm_level_acc,
            "macro_f1": harm_level_macro_f1,
            "macro_precision": harm_level_macro_precision,
            "macro_recall": harm_level_macro_recall,
            "confusion_matrix": harm_level_cm.tolist()
        },
        "target_type_classification": {
            "accuracy": target_type_acc,
            "macro_f1": target_type_macro_f1,
            "macro_precision": target_type_macro_precision,
            "macro_recall": target_type_macro_recall,
            "confusion_matrix": target_type_cm.tolist()
        }
    }


def evaluate_MultiOff(mode: str, model="openai", file_path=None, dataset_base_path=None):
    """
    使用原始数据集作为ground truth评估MultiOff数据集

    Args:
        mode: 评估模式 ("judgments" 或 "SymbolEvolver")
        model: 模型名称
        file_path: solver输出文件路径
        dataset_base_path: 数据集基础路径
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('MultiOff', 'test', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if file_path is None:
        if mode == "judgments":
            file_path = f'../output/{mode}/MultiOff_{model}_{mode}.json'
        elif mode == "SymbolEvolver":
            file_path = f'../output/MultiOff/MultiOff_solver_output1.json'
        else:
            print("wrong mode")
            return

    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)

    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    y_true = []
    y_pred = []

    print("开始评估MultiOff数据集（使用原始数据集作为ground truth）...")

    for item in solver_data:
        meme_id = item['id']
        predicted_label = item['label']

        # 将整数ID转换为字符串格式以匹配原始数据集
        if isinstance(meme_id, int):
            meme_id = str(meme_id)

        # 从原始数据集中获取真实标签
        if meme_id in original_data:
            # MultiOff使用'label'字段，标签已经是数字格式
            ground_truth_label = original_data[meme_id]['label']

            # 确保标签是有效的数字
            if isinstance(ground_truth_label, (int, float)) and ground_truth_label in [0, 1]:

                y_true.append(int(ground_truth_label))
                y_pred.append(int(predicted_label))
            else:
                print(
                    f"警告: meme {meme_id} 的真实标签格式异常: {ground_truth_label} (类型: {type(ground_truth_label)})")
                continue
        else:
            print(f"警告: 未找到meme {meme_id} 在原始数据集中的记录")
            continue

    # 转换为numpy数组
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # 检查是否有足够的数据进行评估
    if len(y_true) == 0:
        print("错误: 没有有效的数据用于评估")
        return None

    # 使用sklearn计算指标
    acc = accuracy_score(y_true, y_pred)

    # 计算混淆矩阵
    cm = confusion_matrix(y_true, y_pred)
    if cm.size == 0:
        print("错误: 无法计算混淆矩阵")
        return None

    tn, fp, fn, tp = cm.ravel()
    balanced_acc = calculate_balanced_accuracy(y_true, y_pred)

    # 计算其他指标
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    mcc = calculate_mcc(tp, tn, fp, fn)

    # 输出结果
    print(f"\n=== MultiOff数据集评估结果 ===")
    print(f"ACC: {acc * 100:.2f}%")
    print(f"BACC: {balanced_acc * 100:.2f}%")
    print(f"MCC: {mcc * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1-Score: {f1_score * 100:.2f}%")
    print(f"TP: {int(tp)}, FP: {int(fp)}")
    print(f"FN: {int(fn)}, TN: {int(tn)}")

    return {
        "total_count": len(y_true),
        "accuracy": acc,
        "balanced_accuracy": balanced_acc,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "mcc": mcc,
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn)
    }


def compare_FHM_errors_and_save_false_images(symbol_file_path=None, judgment_file_path=None, dataset_base_path=None,
                                             img_base_path=None):
    """
    比较FHM数据集中SymbolEvolver和judgment的错误，找出只有SymbolEvolver会犯错的meme，
    并将对应的图像保存到false_img文件夹

    Args:
        symbol_file_path: SymbolEvolver输出文件路径
        judgment_file_path: judgment输出文件路径
        dataset_base_path: 数据集基础路径
        img_base_path: 图像基础路径
    """
    print("开始比较FHM数据集的错误差异...")

    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('FHM', 'test_with_label', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if symbol_file_path is None:
        symbol_file_path = '../output/FHM/old/FHM_solver_output.json'
    if judgment_file_path is None:
        judgment_file_path = r'D:\PythonProject\SymbolEvolver_final\output\judgments\FHM_qwen_judgments.json'
    if img_base_path is None:
        img_base_path = '../dataset/FHM/'

    # 加载SymbolEvolver结果
    symbol_data = load_solver_output_with_error_handling(symbol_file_path)

    # 加载judgment结果
    judgment_data = load_solver_output_with_error_handling(judgment_file_path)

    if not symbol_data or not judgment_data:
        print("无法加载数据文件")
        return

    # 创建结果字典
    symbol_results = {item['id']: int(item['label']) for item in symbol_data}
    judgment_results = {item['id']: int(item['label']) for item in judgment_data}

    # 找出只有SymbolEvolver会犯错的meme
    symbol_only_errors = []

    for meme_id in original_data:
        if meme_id in symbol_results and meme_id in judgment_results:
            ground_truth = original_data[meme_id]['label']
            symbol_pred = symbol_results[meme_id]
            judgment_pred = judgment_results[meme_id]

            # SymbolEvolver预测错误，但judgment预测正确
            if symbol_pred != ground_truth and judgment_pred == ground_truth:
                symbol_only_errors.append({
                    'id': meme_id,
                    'ground_truth': ground_truth,
                    'symbol_pred': symbol_pred,
                    'judgment_pred': judgment_pred,
                    'img_path': original_data[meme_id]['img']
                })

    print(f"找到 {len(symbol_only_errors)} 个只有SymbolEvolver会犯错的meme")

    # 创建false_img文件夹
    false_img_dir = f'{img_base_path}/false_img'
    os.makedirs(false_img_dir, exist_ok=True)

    # 保存图像和错误信息
    error_info = []
    for error in symbol_only_errors:
        meme_id = error['id']
        source_img_path = f"{img_base_path}/{error['img_path']}"
        target_img_path = f"{false_img_dir}/{meme_id}.png"

        try:
            # 复制图像文件
            if os.path.exists(source_img_path):
                shutil.copy2(source_img_path, target_img_path)
                print(f"已保存图像: {meme_id}.png")

                # 记录错误信息
                error_info.append({
                    'meme_id': meme_id,
                    'ground_truth': error['ground_truth'],
                    'symbol_pred': error['symbol_pred'],
                    'judgment_pred': error['judgment_pred'],
                    'img_path': error['img_path']
                })
            else:
                print(f"警告: 图像文件不存在: {source_img_path}")
        except Exception as e:
            print(f"保存图像时出错 {meme_id}: {e}")

    # 保存错误信息到JSON文件
    error_info_file = f"{false_img_dir}/symbol_only_errors.json"
    with open(error_info_file, 'w', encoding='utf-8') as f:
        json.dump(error_info, f, ensure_ascii=False, indent=2)

    print(f"错误信息已保存到: {error_info_file}")
    print(f"共保存了 {len(error_info)} 个图像到 {false_img_dir}")

    # 统计错误类型
    error_stats = {}
    for error in error_info:
        key = f"GT:{error['ground_truth']} -> Symbol:{error['symbol_pred']}"
        error_stats[key] = error_stats.get(key, 0) + 1

    print("\n错误类型统计:")
    for error_type, count in sorted(error_stats.items()):
        print(f"  {error_type}: {count} 个")

    return error_info


def compare_MultiOff_errors_and_save_false_images(symbol_file_path=None, judgment_file_path=None,
                                                  dataset_base_path=None, img_base_path=None):
    """
    比较MultiOff数据集中SymbolEvolver和judgment的错误，找出只有SymbolEvolver会犯错的meme，
    并将对应的图像保存到false_img文件夹

    Args:
        symbol_file_path: SymbolEvolver输出文件路径
        judgment_file_path: judgment输出文件路径
        dataset_base_path: 数据集基础路径
        img_base_path: 图像基础路径
    """
    print("开始比较MultiOff数据集的错误差异...")

    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('MultiOff', 'test', dataset_base_path)

    # 如果没有提供路径，使用默认路径
    if symbol_file_path is None:
        symbol_file_path = '../output/MultiOff/MultiOff_solver_output_2.json'
    if judgment_file_path is None:
        judgment_file_path = '../output/judgments/MultiOff_openai_judgments.json'
    if img_base_path is None:
        img_base_path = '../dataset/MultiOff/img/'

    # 加载SymbolEvolver结果
    symbol_data = load_solver_output_with_error_handling(symbol_file_path)

    # 加载judgment结果
    judgment_data = load_solver_output_with_error_handling(judgment_file_path)

    if not symbol_data or not judgment_data:
        print("无法加载数据文件")
        return

    # 创建结果字典
    symbol_results = {item['id']: int(item['label']) for item in symbol_data}
    judgment_results = {item['id']: int(item['label']) for item in judgment_data}

    # 找出只有SymbolEvolver会犯错的meme
    symbol_only_errors = []

    for meme_id in original_data:
        if meme_id in symbol_results and meme_id in judgment_results:
            ground_truth = original_data[meme_id]['label']
            symbol_pred = symbol_results[meme_id]
            judgment_pred = judgment_results[meme_id]

            # SymbolEvolver预测错误，但judgment预测正确
            if symbol_pred != ground_truth and judgment_pred == ground_truth:
                symbol_only_errors.append({
                    'id': meme_id,
                    'ground_truth': ground_truth,
                    'symbol_pred': symbol_pred,
                    'judgment_pred': judgment_pred,
                    'img_path': original_data[meme_id]['img']
                })

    print(f"找到 {len(symbol_only_errors)} 个只有SymbolEvolver会犯错的meme")

    # 创建false_img文件夹
    false_img_dir = f'{img_base_path}/false_img'
    os.makedirs(false_img_dir, exist_ok=True)

    # 保存图像和错误信息
    error_info = []
    for error in symbol_only_errors:
        meme_id = error['id']
        source_img_path = f"{img_base_path}/{error['img_path']}"
        # 获取文件扩展名
        _, ext = os.path.splitext(error['img_path'])
        target_img_path = f"{false_img_dir}/{meme_id}{ext}"

        try:
            # 复制图像文件
            if os.path.exists(source_img_path):
                shutil.copy2(source_img_path, target_img_path)
                print(f"已保存图像: {meme_id}{ext}")

                # 记录错误信息
                error_info.append({
                    'meme_id': meme_id,
                    'ground_truth': error['ground_truth'],
                    'symbol_pred': error['symbol_pred'],
                    'judgment_pred': error['judgment_pred'],
                    'img_path': error['img_path']
                })
            else:
                print(f"警告: 图像文件不存在: {source_img_path}")
        except Exception as e:
            print(f"保存图像时出错 {meme_id}: {e}")

    # 保存错误信息到JSON文件
    error_info_file = f"{false_img_dir}/symbol_only_errors.json"
    with open(error_info_file, 'w', encoding='utf-8') as f:
        json.dump(error_info, f, ensure_ascii=False, indent=2)

    print(f"错误信息已保存到: {error_info_file}")
    print(f"共保存了 {len(error_info)} 个图像到 {false_img_dir}")

    # 统计错误类型
    error_stats = {}
    for error in error_info:
        key = f"GT:{error['ground_truth']} -> Symbol:{error['symbol_pred']}"
        error_stats[key] = error_stats.get(key, 0) + 1

    print("\n错误类型统计:")
    for error_type, count in sorted(error_stats.items()):
        print(f"  {error_type}: {count} 个")

    return error_info


def save_all_symbol_evolver_errors(dataset_name, solver_file_path=None, img_base_path=None, dataset_base_path=None):
    """
    保存SymbolEvolver在指定数据集上犯的所有错误到false_img_all文件夹

    Args:
        dataset_name: 数据集名称 ('FHM', 'HarM', 'HarM-P', 'MultiOff')
        solver_file_path: solver输出文件路径，如果为None则使用默认路径
        img_base_path: 图像基础路径，如果为None则使用默认路径
        dataset_base_path: 数据集基础路径，如果为None则使用默认路径
    """
    print(f"开始保存 {dataset_name} 数据集中SymbolEvolver的所有错误...")

    # 加载原始数据集作为ground truth
    if dataset_name == 'FHM':
        original_data = load_original_dataset('FHM', 'test_with_label', dataset_base_path)
        if solver_file_path is None:
            solver_file_path = '../output/FHM/old/FHM_solver_output.json'
        if img_base_path is None:
            img_base_path = '../dataset/FHM/'
    elif dataset_name == 'HarM':
        original_data = load_original_dataset('HarM', 'test', dataset_base_path)
        if solver_file_path is None:
            solver_file_path = '../output/HarM/HarM_solver_output_full.json'
        if img_base_path is None:
            img_base_path = '../dataset/HarM/img/'
    elif dataset_name == 'HarM-P':
        original_data = load_original_dataset('HarM-P', 'test', dataset_base_path)
        if solver_file_path is None:
            solver_file_path = '../output/HarM/HarM-P_solver_output.json'
        if img_base_path is None:
            img_base_path = '../dataset/HarM-P/img/'
    elif dataset_name == 'MultiOff':
        original_data = load_original_dataset('MultiOff', 'test', dataset_base_path)
        if solver_file_path is None:
            solver_file_path = '../output/MultiOff/MultiOff_solver_output_2.json'
        if img_base_path is None:
            img_base_path = '../dataset/MultiOff/img/'
    else:
        print(f"不支持的数据集: {dataset_name}")
        return

    # 加载SymbolEvolver结果
    solver_data = load_solver_output_with_error_handling(solver_file_path)

    if not solver_data:
        print(f"无法加载solver数据: {solver_file_path}")
        return

    # 创建结果字典
    solver_results = {}
    for item in solver_data:
        if dataset_name in ['HarM', 'HarM-P']:
            # HarM数据集需要特殊处理标签格式
            predicted_raw = item['label']
            if isinstance(predicted_raw, int):
                predicted_num = [predicted_raw, 0]
            elif isinstance(predicted_raw, list):
                predicted_num = predicted_raw
            else:
                predicted_num = [0, 0]
            solver_results[item['id']] = predicted_num
        else:
            solver_results[item['id']] = int(item['label'])

    # 找出所有SymbolEvolver犯的错误
    all_errors = []

    for meme_id in original_data:
        if meme_id in solver_results:
            if dataset_name in ['HarM', 'HarM-P']:
                # HarM数据集的标签处理
                ground_truth_str = original_data[meme_id]['labels']
                ground_truth_num = convert_harM_str_to_num(ground_truth_str)
                predicted_num = solver_results[meme_id]

                # 比较harm level (第一个元素)
                if predicted_num[0] != ground_truth_num[0]:
                    all_errors.append({
                        'id': meme_id,
                        'ground_truth': ground_truth_num,
                        'predicted': predicted_num,
                        'img_path': original_data[meme_id]['img']
                    })
            else:
                # 其他数据集的标签处理
                ground_truth_label = original_data[meme_id]['label']
                predicted_label = solver_results[meme_id]

                if predicted_label != ground_truth_label:
                    all_errors.append({
                        'id': meme_id,
                        'ground_truth': ground_truth_label,
                        'predicted': predicted_label,
                        'img_path': original_data[meme_id]['img']
                    })

    print(f"找到 {len(all_errors)} 个SymbolEvolver错误")

    # 创建false_img_all文件夹
    false_img_dir = f'{img_base_path}/false_img_all'
    os.makedirs(false_img_dir, exist_ok=True)

    # 保存图像和错误信息
    error_info = []
    for error in all_errors:
        meme_id = error['id']
        source_img_path = f"{img_base_path}/{error['img_path']}"

        # 获取文件扩展名
        _, ext = os.path.splitext(error['img_path'])
        if not ext:  # 如果没有扩展名，根据数据集设置默认扩展名
            if dataset_name == 'FHM':
                ext = '.png'
            elif dataset_name in ['HarM', 'HarM-P']:
                ext = '.png'
            elif dataset_name == 'MultiOff':
                ext = '.png'  # 大部分是png，少数是jpg

        target_img_path = f"{false_img_dir}/{meme_id}{ext}"

        try:
            # 复制图像文件
            if os.path.exists(source_img_path):
                shutil.copy2(source_img_path, target_img_path)
                print(f"已保存图像: {meme_id}{ext}")

                # 记录错误信息
                error_info.append({
                    'meme_id': meme_id,
                    'ground_truth': error['ground_truth'],
                    'predicted': error['predicted'],
                    'img_path': error['img_path']
                })
            else:
                print(f"警告: 图像文件不存在: {source_img_path}")
        except Exception as e:
            print(f"保存图像时出错 {meme_id}: {e}")

    # 保存错误信息到JSON文件
    error_info_file = f"{false_img_dir}/all_symbol_evolver_errors.json"
    with open(error_info_file, 'w', encoding='utf-8') as f:
        json.dump(error_info, f, ensure_ascii=False, indent=2)

    print(f"错误信息已保存到: {error_info_file}")
    print(f"共保存了 {len(error_info)} 个图像到 {false_img_dir}")

    # 统计错误类型
    error_stats = {}
    for error in error_info:
        if dataset_name in ['HarM', 'HarM-P']:
            # HarM数据集的错误统计
            gt_harm = error['ground_truth'][0]
            pred_harm = error['predicted'][0]
            key = f"GT_Harm:{gt_harm} -> Pred_Harm:{pred_harm}"
        else:
            # 其他数据集的错误统计
            key = f"GT:{error['ground_truth']} -> Pred:{error['predicted']}"
        error_stats[key] = error_stats.get(key, 0) + 1

    print(f"\n{dataset_name} 数据集错误类型统计:")
    for error_type, count in sorted(error_stats.items()):
        print(f"  {error_type}: {count} 个")

    return error_info


if __name__ == "__main__":
    # ==================== 配置区域 ====================
    # 在这里修改所有配置，不需要在代码中间翻找
    
    # 基本配置
    mode = "SymbolEvolver"  # "judgments" 或 "SymbolEvolver"
    model = "qwen"  # "openai" 或 "qwen"
    
    # 路径配置
    DATASET_BASE_PATH = "/mnt/sda/minyu/Dataset/full/dataset"  # 数据集基础路径
    BASE_OUTPUT_PATH = "../output"  # 输出文件基础路径
    JUDGMENT_BASE_PATH = r"D:\PythonProject\SymbolEvolver_final\output\judgments"  # judgment文件路径
    
    # 各数据集的图像基础路径
    IMG_BASE_PATHS = {
        'FHM': f"{DATASET_BASE_PATH}/FHM",
        'HarM': f"{DATASET_BASE_PATH}/HarM/img",
        'HarM-P': f"{DATASET_BASE_PATH}/HarM-P/img", 
        'MultiOff': f"{DATASET_BASE_PATH}/MultiOff/img"
    }
    
    # 各数据集的输出文件路径
    FHM_PATHS = {
        "judgments": f"{JUDGMENT_BASE_PATH}/FHM_qwen_judgments_simple_dataset_definition.json",
        "SymbolEvolver": f"{BASE_OUTPUT_PATH}/FHM/FHM_solver_output.json"
    }
    
    HARM_PATHS = {
        "judgments": f"{BASE_OUTPUT_PATH}/{mode}/HarM_{model}_{mode}.json",
        "SymbolEvolver": f"{BASE_OUTPUT_PATH}/HarM/HarM_solver_output.json"
    }
    
    HARM_P_PATHS = {
        "judgments": f"{BASE_OUTPUT_PATH}/{mode}/HarM-P_{model}_{mode}.json",
        "SymbolEvolver": f"{BASE_OUTPUT_PATH}/HarM/HarM-P_solver_output.json"
    }
    
    MULTIOFF_PATHS = {
        "judgments": f"{BASE_OUTPUT_PATH}/{mode}/MultiOff_{model}_{mode}.json",
        "SymbolEvolver": f"{BASE_OUTPUT_PATH}/MultiOff/MultiOff_solver_output_intern.json"
    }
    
    # 比较函数使用的路径
    FHM_COMPARISON_PATHS = {
        "symbol": f"{BASE_OUTPUT_PATH}/FHM/FHM_solver_output.json",
        "judgment": f"{JUDGMENT_BASE_PATH}/FHM_qwen_judgments.json"
    }
    
    MULTIOFF_COMPARISON_PATHS = {
        "symbol": f"{BASE_OUTPUT_PATH}/MultiOff/MultiOff_solver_output.json",
        "judgment": f"{BASE_OUTPUT_PATH}/judgments/MultiOff_openai_judgments.json"
    }
    
    # ==================== 执行区域 ====================
    # 取消注释来运行相应的功能
    
    # 执行评估
    # evaluate_FHM(mode=mode, model=model, file_path=FHM_PATHS[mode], dataset_base_path=DATASET_BASE_PATH)
    evaluate_HarM(mode=mode, model=model, file_path=HARM_PATHS[mode], dataset_base_path=DATASET_BASE_PATH)
    # evaluate_HarM_P(mode=mode, model=model, file_path=HARM_P_PATHS[mode], dataset_base_path=DATASET_BASE_PATH)
    # evaluate_MultiOff(mode=mode, model=model, file_path=MULTIOFF_PATHS[mode], dataset_base_path=DATASET_BASE_PATH)
    #
    # 比较错误并保存图像
    # compare_FHM_errors_and_save_false_images(
    #     symbol_file_path=FHM_COMPARISON_PATHS["symbol"],
    #     judgment_file_path=FHM_COMPARISON_PATHS["judgment"],
    #     dataset_base_path=DATASET_BASE_PATH,
    #     img_base_path=IMG_BASE_PATHS['FHM']
    # )
    # compare_MultiOff_errors_and_save_false_images(
    #     symbol_file_path=MULTIOFF_COMPARISON_PATHS["symbol"],
    #     judgment_file_path=MULTIOFF_COMPARISON_PATHS["judgment"],
    #     dataset_base_path=DATASET_BASE_PATH,
    #     img_base_path=IMG_BASE_PATHS['MultiOff']
    # )
    
    # 保存所有SymbolEvolver错误
    # save_all_symbol_evolver_errors('FHM', dataset_base_path=DATASET_BASE_PATH, img_base_path=IMG_BASE_PATHS['FHM'])
    # save_all_symbol_evolver_errors('HarM', dataset_base_path=DATASET_BASE_PATH, img_base_path=IMG_BASE_PATHS['HarM'])
    # save_all_symbol_evolver_errors('HarM-P', dataset_base_path=DATASET_BASE_PATH, img_base_path=IMG_BASE_PATHS['HarM-P'])
    # save_all_symbol_evolver_errors('MultiOff', dataset_base_path=DATASET_BASE_PATH, img_base_path=IMG_BASE_PATHS['MultiOff'])