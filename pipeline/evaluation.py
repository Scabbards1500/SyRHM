import json
from config import Config, DatasetConfig
import numpy as np
from sklearn.metrics import roc_auc_score, accuracy_score, confusion_matrix, multilabel_confusion_matrix
import re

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

def calculate_auc(y_true, y_pred_proba):
    """计算AUC分数"""
    try:
        return roc_auc_score(y_true, y_pred_proba)
    except:
        return 0.0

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
                target_num = 1
            elif target_type == "organization":
                target_num = 2
            elif target_type == "community":
                target_num = 3
            elif target_type == "society":
                target_num = 4
            else:
                target_num = 0  # 默认值

            return [harm_num, target_num]

    # 如果输入不是预期的格式，返回默认值
    return [0, 0]

def load_original_dataset(dataset_name, mode='train'):
    """
    加载原始数据集（train.jsonl或test.jsonl）
    """
    file_path = f'../dataset/{dataset_name}/{mode}.jsonl'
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
                            print(f"跳过第{i+1}行，无法解析: {line[:100]}...")
                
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

def evaluate_FHM(mode:str,model="openai"):
    """
    使用原始数据集作为ground truth评估FHM数据集
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('FHM', 'train')
    if mode == "judgments":
        file_path = f'../output/{mode}/FHM_{model}_{mode}.json'
    elif mode == "SymbolEvolver":
        file_path = f'../output/FHM/FHM_solver_output.json'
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
        meme_id = int(item['id'])
        predicted_label = int(item['label'])

        # 从原始数据集中获取真实标签
        if meme_id in original_data:
            ground_truth_label = original_data[meme_id]['label']
            y_true.append(ground_truth_label)
            y_pred.append(predicted_label)
        else:
            print(f"警告: 未找到meme {meme_id} 在原始数据集中的记录")
            continue

    # 转换为numpy数组
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # 使用sklearn计算指标
    acc = accuracy_score(y_true, y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    auc_score = calculate_auc(y_true, y_pred)
    
    # 计算其他指标
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    # 输出结果
    print(f"\n=== FHM数据集评估结果 ===")
    print(f"ACC: {acc * 100:.2f}%")
    print(f"AUC: {auc_score * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1-Score: {f1_score * 100:.2f}%")
    print(f"TP: {int(tp)}, FP: {int(fp)}")
    print(f"FN: {int(fn)}, TN: {int(tn)}")

    return {
        "total_count": len(y_true),
        "accuracy": acc,
        "auc": auc_score,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn)
    }

def evaluate_HarM(mode:str,model="openai"):
    """
    使用原始数据集作为ground truth评估HarM数据集
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('HarM', 'train')
    if mode == "judgments":
        file_path = f'../output/{mode}/HarM_{model}_{mode}.json'
    elif mode == "SymbolEvolver":
        file_path = f'../output/HarM/HarM_solver_output.json'
    else:
        print("wrong mode")
        return
    
    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)
    
    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    y_true_harm = []
    y_pred_harm = []
    y_true_target = []
    y_pred_target = []
    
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

        # 收集harm level数据（二分类：harmful vs not harmful）
        y_true_harm.append(1 if ground_truth_num[0] > 0 else 0)
        y_pred_harm.append(1 if predicted_num[0] > 0 else 0)
        
        # 收集target type数据（仅对harmful memes）
        if ground_truth_num[0] > 0 and predicted_num[0] > 0:
            y_true_target.append(ground_truth_num[1])
            y_pred_target.append(predicted_num[1])

    # 转换为numpy数组
    y_true_harm = np.array(y_true_harm)
    y_pred_harm = np.array(y_pred_harm)
    
    # 计算harm level指标
    harm_acc = accuracy_score(y_true_harm, y_pred_harm)
    harm_tn, harm_fp, harm_fn, harm_tp = confusion_matrix(y_true_harm, y_pred_harm).ravel()
    harm_auc = calculate_auc(y_true_harm, y_pred_harm)
    
    # 计算target type指标（如果有数据）
    target_acc = 0
    target_cm = None
    if len(y_true_target) > 0:
        y_true_target = np.array(y_true_target)
        y_pred_target = np.array(y_pred_target)
        target_acc = accuracy_score(y_true_target, y_pred_target)
        target_cm = confusion_matrix(y_true_target, y_pred_target)
    
    # 输出结果
    print(f"\n=== HarM数据集评估结果 ===")
    print(f"Harm Level ACC: {harm_acc * 100:.2f}%")
    print(f"Harm Level AUC: {harm_auc * 100:.2f}%")
    print(f"Harm Level - TP: {int(harm_tp)}, FP: {int(harm_fp)}, FN: {int(harm_fn)}, TN: {int(harm_tn)}")
    
    if len(y_true_target) > 0:
        print(f"Target Type ACC: {target_acc * 100:.2f}%")
        print(f"Target Type Confusion Matrix:")
        print(target_cm)
    else:
        print("Target Type: 没有harmful样本用于评估")

    return {
        "total_count": len(y_true_harm),
        "harm_level": {
            "accuracy": harm_acc,
            "auc": harm_auc,
            "tp": int(harm_tp),
            "tn": int(harm_tn),
            "fp": int(harm_fp),
            "fn": int(harm_fn)
        },
        "target_type": {
            "accuracy": target_acc,
            "confusion_matrix": target_cm.tolist() if target_cm is not None else None,
            "sample_count": len(y_true_target)
        }
    }

def evaluate_MAMI(mode:str,model="openai"):
    """
    使用原始数据集作为ground truth评估MAMI数据集
    """
    # 加载原始数据集作为ground truth
    original_data = load_original_dataset('MAMI', 'train')
    if mode == "judgments":
        file_path = f'../output/{mode}/MAMI_{model}_{mode}.json'
    elif mode == "SymbolEvolver":
        file_path = f'../output/MAMI/MAMI_solver_output.json'
    else:
        print("wrong mode")
        return
    
    # 使用新的错误处理函数加载预测数据
    solver_data = load_solver_output_with_error_handling(file_path)
    
    if not solver_data:
        print(f"无法加载solver数据: {file_path}")
        return

    # 准备数据用于sklearn计算
    y_true_all = []
    y_pred_all = []
    
    print("开始评估MAMI数据集（使用原始数据集作为ground truth）...")

    for item in solver_data:
        meme_id = item['id']
        predicted = item['label']

        # 将整数ID转换为字符串格式以匹配原始数据集
        if isinstance(meme_id, int):
            meme_id = str(meme_id)
        if original_data[meme_id]['labels'][0] != predicted[0]:
            print(f"{meme_id}:{original_data[meme_id]['labels'][0]}")
        # 从原始数据集中获取真实标签
        if meme_id in original_data:
            ground_truth = original_data[meme_id]['labels']  # MAMI使用'labels'字段，已经是数字格式 [dim0,dim1,dim2,dim3,dim4]
            y_true_all.append(ground_truth)
            y_pred_all.append(predicted)
        else:
            print(f"警告: 未找到meme {meme_id} (类型: {type(meme_id)}) 在原始数据集中的记录")
            continue

    # 转换为numpy数组
    y_true_all = np.array(y_true_all)
    y_pred_all = np.array(y_pred_all)

    # Step 1: misogynous (dim0)
    miso_true = y_true_all[:, 0]
    miso_pred = y_pred_all[:, 0]
    miso_acc = accuracy_score(miso_true, miso_pred)
    miso_tn, miso_fp, miso_fn, miso_tp = confusion_matrix(miso_true, miso_pred).ravel()
    miso_auc = calculate_auc(miso_true, miso_pred)

    # Step 2: subtypes（仅在 misogynous == 1 下评估）
    subtype_mask = miso_true == 1
    subtype_true = y_true_all[subtype_mask][:, 1:]
    subtype_pred = y_pred_all[subtype_mask][:, 1:]

    subtype_stats = []
    if len(subtype_true) > 0:
        mcm = multilabel_confusion_matrix(subtype_true, subtype_pred)
        
        for i in range(subtype_true.shape[1]):
            acc = accuracy_score(subtype_true[:, i], subtype_pred[:, i])
            tn, fp, fn, tp = mcm[i].ravel()
            subtype_stats.append({
                "label_id": i,
                "accuracy": acc,
                "tp": int(tp), "tn": int(tn),
                "fp": int(fp), "fn": int(fn)
            })
        
        macro_acc = np.mean([s["accuracy"] for s in subtype_stats])
    else:
        macro_acc = 0
        subtype_stats = []
    
    # 输出结果
    print(f"\n=== MAMI数据集评估结果 ===")
    print(f"Misogynous ACC: {miso_acc * 100:.2f}%")
    print(f"Misogynous AUC: {miso_auc * 100:.2f}%")
    print(f"Misogynous - TP: {int(miso_tp)}, FP: {int(miso_fp)}, FN: {int(miso_fn)}, TN: {int(miso_tn)}")
    
    if len(subtype_true) > 0:
        print(f"Subtypes Macro ACC: {macro_acc * 100:.2f}%")
        print(f"Subtypes per label:")
        dimension_names = ["Shaming", "Stereotype", "Objectification", "Violence"]
        for i, stats in enumerate(subtype_stats):
            print(f"  {dimension_names[i]}: ACC {stats['accuracy'] * 100:.2f}%, TP {stats['tp']}, FP {stats['fp']}, FN {stats['fn']}, TN {stats['tn']}")
    else:
        print("Subtypes: 没有positive misogynous样本")

    return {
        "total_count": len(y_true_all),
        "misogynous": {
            "accuracy": miso_acc,
            "auc": miso_auc,
            "tp": int(miso_tp),
            "tn": int(miso_tn),
            "fp": int(miso_fp),
            "fn": int(miso_fn)
        },
        "subtypes": {
            "macro_accuracy": macro_acc,
            "per_label": subtype_stats,
            "sample_count": len(subtype_true)
        }
    }

if __name__ == "__main__":
    # 使用原始数据集作为ground truth的评估方法
    # mode = "judgments"
    mode = "SymbolEvolver"
    # model = "openai"
    model = "qwen"
    evaluate_FHM(mode=mode,model=model)
    evaluate_HarM(mode=mode,model=model)
    evaluate_MAMI(mode=mode,model=model)