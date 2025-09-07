import ast
import re
import json
from typing import Dict, Any, Optional
import demjson3
import json5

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
            # print(f"1:{fixed_json}\n")
            fixed_json = re.sub(r'\r(?=[^"]*"[^"]*"[^"]*$)', '\\r', fixed_json)
            # print(f"2:{fixed_json}\n")
            # 修复引号问题 - 在字符串内部的双引号前加转义
            fixed_json = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', fixed_json)
            # print(f"3:{fixed_json}\n")
            # 修复无效的转义字符
            fixed_json = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', fixed_json)
            # print(f"4:{fixed_json}\n")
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


def extract_clean_json_string(raw_text):
    """
    从模型输出中提取干净的 JSON 字符串，支持括号匹配裁剪
    """
    if isinstance(raw_text, dict):
        content = raw_text.get("content", "")
    else:
        content = raw_text

    # 1. 提取被 ```json ... ``` 包裹的内容（优先）
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    else:
        cleaned = content.strip()
    # 2. 尝试使用括号匹配裁剪出完整 JSON（从第一个 { 开始，到匹配的 } 结束）
    def extract_json_by_brace_matching(text):
        """
        提取从第二个 { 到倒数第二个 } 的完整 JSON 字符串
        """
        # 找出所有花括号的位置
        open_indices = [i for i, c in enumerate(text) if c == '{']
        close_indices = [i for i, c in enumerate(text) if c == '}']

        # 条件检查：至少两个 `{` 和两个 `}`
        if len(open_indices) < 2 or len(close_indices) < 2:
            return text.strip()  # fallback：返回原始

        # 获取第二个 { 的起点 和 倒数第二个 } 的终点
        start = open_indices[1]
        end = close_indices[-2] + 1  # 包括最后一个 }

        # 截取这段 JSON 区间
        return text[start:end].strip()

    cleaned = extract_json_by_brace_matching(cleaned)
    # 3. 解码转义字符（可选）
    try:
        cleaned = cleaned.encode('utf-8').decode('unicode_escape')
    except Exception as e:
        print("⚠️ 转义恢复失败:", e)

    return cleaned



def extract_json_from_result(raw_text):
    """
    从模型输出中提取干净的 JSON 字符串，支持括号匹配裁剪
    """
    if isinstance(raw_text, dict):
        content = raw_text.get("content", "")
    else:
        content = raw_text

    # 1. 提取被 ```json ... ``` 包裹的内容（优先）
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    else:
        cleaned = content.strip()
    # 2. 尝试使用括号匹配裁剪出完整 JSON（从第一个 { 开始，到匹配的 } 结束）
    def extract_json_by_brace_matching(text):
        """
        提取从第二个 { 到倒数第二个 } 的完整 JSON 字符串
        """
        # 找出所有花括号的位置
        open_indices = [i for i, c in enumerate(text) if c == '{']
        close_indices = [i for i, c in enumerate(text) if c == '}']

        # 条件检查：至少两个 `{` 和两个 `}`
        if len(open_indices) < 2 or len(close_indices) < 2:
            return text.strip()  # fallback：返回原始

        # 获取第二个 { 的起点 和 倒数第二个 } 的终点
        start = open_indices[0]
        end = close_indices[-1]+1  # 包括最后一个 }

        # 截取这段 JSON 区间
        return text[start:end].strip()


    cleaned = extract_json_by_brace_matching(cleaned)
    # print(type(cleaned))
    return cleaned

# 第二步：把字符串解析为 JSON 对象（支持 fallback）
def parse_clean_json(clean_json_str):
    """
    将清理后的 JSON 字符串转换为 Python 对象
    """
    # 优先标准 JSON
    try:
        return json.loads(clean_json_str)
    except json.JSONDecodeError:
        pass

    # 尝试解析 Python 字典格式
    try:
        return ast.literal_eval(clean_json_str)
    except Exception:
        pass

    # 最后用安全解析
    return safe_json_parse(clean_json_str, None)


def process_model_response_simple(result):
    """简单的模型响应处理方法"""
    if isinstance(result, dict) and 'content' in result:
        content_str = result['content']

        # 方法1: 使用ast.literal_eval (更安全)
        try:
            import ast
            content_dict = ast.literal_eval(content_str)
            return content_dict
        except (ValueError, SyntaxError):
            pass

        # 方法2: 使用正则表达式提取关键信息
        try:
            import re

            # 提取elements
            elements_match = re.search(r'"elements":\s*\[([^\]]+)\]', content_str)
            elements = []
            if elements_match:
                elements_str = elements_match.group(1)
                # 提取引号内的内容
                elements = re.findall(r'"([^"]+)"', elements_str)

            # 提取description
            desc_match = re.search(r'"description":\s*"([^"]+)"', content_str)
            description = desc_match.group(1) if desc_match else ""

            return {
                "elements": elements,
                "description": description
            }
        except Exception as e:
            print(f"Regex extraction failed: {e}")
            return result

    return result


def fix_model_output(result_str):
    """
    修复模型输出的JSON格式问题

    Args:
        result_str (str): 模型返回的原始字符串

    Returns:
        dict: 修复后的字典
    """
    try:
        # 如果已经是字典，直接返回
        if isinstance(result_str, dict):
            return result_str

        # 如果输入是字符串，尝试解析
        if isinstance(result_str, str):
            # 尝试直接解析
            try:
                return json.loads(result_str)
            except json.JSONDecodeError:
                pass

            # 如果直接解析失败，尝试修复常见问题
            fixed_str = result_str

            # 修复1: 处理solution字段中的列表格式问题
            # 将 "solution": [\n    "Step 1: ...", \n    "Step 2: ...", \n    "label": 1\n  ] 修复为正确的格式
            solution_pattern = r'"solution":\s*\[\s*((?:[^[\]]|\[[^[\]]*\])*)\s*\]'
            match = re.search(solution_pattern, fixed_str)

            if match:
                solution_content = match.group(1)

                # 分离solution步骤和label
                lines = [line.strip() for line in solution_content.split('\n') if line.strip()]

                # 找到label行
                label_line = None
                solution_steps = []

                for line in lines:
                    if line.startswith('"label"'):
                        label_line = line
                    elif line.startswith('"') and line.endswith('",'):
                        # 这是solution步骤
                        step = line.rstrip(',').strip('"')
                        if step:
                            solution_steps.append(step)
                    elif line.startswith('"') and not line.endswith('",'):
                        # 这是最后一个step（没有逗号）
                        step = line.strip('"')
                        if step:
                            solution_steps.append(step)

                # 重构JSON结构
                fixed_json = {
                    "translated_dataset_content": {
                        "solution": solution_steps,
                        "label": None
                    },
                    "translated_related_imgs": [],
                    "symbolic_definitions": []
                }

                # 提取label值
                if label_line:
                    label_match = re.search(r'"label":\s*(\d+)', label_line)
                    if label_match:
                        fixed_json["translated_dataset_content"]["label"] = int(label_match.group(1))

                return fixed_json

            # 修复2: 尝试提取JSON部分
            json_start = fixed_str.find('{')
            json_end = fixed_str.rfind('}')

            if json_start != -1 and json_end != -1:
                json_part = fixed_str[json_start:json_end + 1]
                try:
                    parsed = json.loads(json_part)

                    # 检查是否需要重构
                    if 'solution' in parsed and isinstance(parsed['solution'], list):
                        # 重构为正确的格式
                        fixed_json = {
                            "translated_dataset_content": {
                                "solution": parsed['solution'],
                                "label": parsed.get('label', None)
                            },
                            "translated_related_imgs": [],
                            "symbolic_definitions": []
                        }
                        return fixed_json
                    else:
                        return parsed

                except json.JSONDecodeError:
                    pass

        # 如果所有修复方法都失败，返回错误结构
        return {
            "translated_dataset_content": {
                "solution": ["Error: Could not parse model output"],
                "label": None
            },
            "translated_related_imgs": [],
            "symbolic_definitions": []
        }

    except Exception as e:
        print(f"Error in fix_model_output: {e}")
        return {
            "translated_dataset_content": {
                "solution": [f"Error: {str(e)}"],
                "label": None
            },
            "translated_related_imgs": [],
            "symbolic_definitions": []
        }
