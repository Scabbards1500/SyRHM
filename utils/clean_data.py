import re
import json

def clean_input(retrieved_list):
    cleaned = []
    for r in retrieved_list:
        r = dict(r)
        if "label" in r:
            del r["label"]
        if "image_path" in r:
            del r["image_path"]
        cleaned.append(r)
    return cleaned


def safe_json_parse(json_str, default_result=None):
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