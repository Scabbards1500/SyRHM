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
        # First try direct parsing
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")

        # Try to fix common JSON format issues
        try:
            # Fix 1: Handle unescaped newlines and quotes
            fixed_json = json_str

            # Fix newline issues
            fixed_json = re.sub(r'\n(?=[^"]*"[^"]*"[^"]*$)', '\\n', fixed_json)
            # print(f"1:{fixed_json}\n")
            fixed_json = re.sub(r'\r(?=[^"]*"[^"]*"[^"]*$)', '\\r', fixed_json)
            # print(f"2:{fixed_json}\n")
            # Fix quote issues - add escape before double quotes inside strings
            fixed_json = re.sub(r'(?<!\\)"(?=.*"[^"]*$)', '\\"', fixed_json)
            # print(f"3:{fixed_json}\n")
            # Fix invalid escape characters
            fixed_json = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', fixed_json)
            # print(f"4:{fixed_json}\n")
            # Try to parse the fixed JSON
            return json.loads(fixed_json)

        except json.JSONDecodeError as e2:
            print(f"Still unable to parse JSON after fixing: {e2}")

            # Try to extract key information
            try:
                # Extract label information
                label_match = re.search(r'"label":\s*\[([^\]]+)\]', json_str)
                if label_match:
                    label_str = label_match.group(1)
                    # Parse label array
                    label_parts = re.findall(r'\d+', label_str)
                    if label_parts:
                        label = [int(x) for x in label_parts]
                        return {"label": label, "symbolic_solution": ["JSON parsing failed, but extracted label information"]}

                # If unable to extract label, return default value
                return default_result

            except Exception as e3:
                print(f"Failed to extract key information: {e3}")
                return default_result


def extract_clean_json_string(raw_text):
    """
    Extract clean JSON string from model output, supports bracket matching cropping
    """
    if isinstance(raw_text, dict):
        content = raw_text.get("content", "")
    else:
        content = raw_text

    # 1. Extract content wrapped by ```json ... ``` (priority)
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    else:
        cleaned = content.strip()
    # 2. Try to use bracket matching to crop out complete JSON (from first { to matching })
    def extract_json_by_brace_matching(text):
        """
        Extract complete JSON string from second { to second-to-last }
        """
        # Find all brace positions
        open_indices = [i for i, c in enumerate(text) if c == '{']
        close_indices = [i for i, c in enumerate(text) if c == '}']

        # Condition check: at least two `{` and two `}`
        if len(open_indices) < 2 or len(close_indices) < 2:
            return text.strip()  # fallback: return original

        # Get start of second { and end of second-to-last }
        start = open_indices[1]
        end = close_indices[-2] + 1  # Include the last }

        # Extract this JSON segment
        return text[start:end].strip()

    cleaned = extract_json_by_brace_matching(cleaned)
    # 3. Decode escape characters (optional)
    try:
        cleaned = cleaned.encode('utf-8').decode('unicode_escape')
    except Exception as e:
        print("⚠️ Escape recovery failed:", e)

    return cleaned



def extract_json_from_result(raw_text):
    """
    Extract clean JSON string from model output, supports bracket matching cropping
    """
    if isinstance(raw_text, dict):
        content = raw_text.get("content", "")
    else:
        content = raw_text

    # 1. Extract content wrapped by ```json ... ``` (priority)
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    else:
        cleaned = content.strip()
    # 2. Try to use bracket matching to crop out complete JSON (from first { to matching })
    def extract_json_by_brace_matching(text):
        """
        Extract complete JSON string from second { to second-to-last }
        """
        # Find all brace positions
        open_indices = [i for i, c in enumerate(text) if c == '{']
        close_indices = [i for i, c in enumerate(text) if c == '}']

        # Condition check: at least two `{` and two `}`
        if len(open_indices) < 2 or len(close_indices) < 2:
            return text.strip()  # fallback: return original

        # Get start of second { and end of second-to-last }
        start = open_indices[0]
        end = close_indices[-1]+1  # Include the last }

        # Extract this JSON segment
        return text[start:end].strip()


    cleaned = extract_json_by_brace_matching(cleaned)
    # print(type(cleaned))
    return cleaned

# Step 2: Parse string into JSON object (supports fallback)
def parse_clean_json(clean_json_str):
    """
    Convert cleaned JSON string to Python object
    """
    # Prefer standard JSON
    try:
        return json.loads(clean_json_str)
    except json.JSONDecodeError:
        pass

    # Try to parse Python dictionary format
    try:
        return ast.literal_eval(clean_json_str)
    except Exception:
        pass

    # Finally use safe parsing
    return safe_json_parse(clean_json_str, None)


def process_model_response_simple(result):
    """Simple model response processing method"""
    if isinstance(result, dict) and 'content' in result:
        content_str = result['content']

        # Method 1: Use ast.literal_eval (safer)
        try:
            import ast
            content_dict = ast.literal_eval(content_str)
            return content_dict
        except (ValueError, SyntaxError):
            pass

        # Method 2: Use regex to extract key information
        try:
            import re

            # Extract elements
            elements_match = re.search(r'"elements":\s*\[([^\]]+)\]', content_str)
            elements = []
            if elements_match:
                elements_str = elements_match.group(1)
                # Extract content within quotes
                elements = re.findall(r'"([^"]+)"', elements_str)

            # Extract description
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
    Fix JSON format issues in model output

    Args:
        result_str (str): Raw string returned by model

    Returns:
        dict: Fixed dictionary
    """
    try:
        # If already a dictionary, return directly
        if isinstance(result_str, dict):
            return result_str

        # If input is string, try to parse
        if isinstance(result_str, str):
            # Try direct parsing
            try:
                return json.loads(result_str)
            except json.JSONDecodeError:
                pass

            # If direct parsing fails, try to fix common issues
            fixed_str = result_str

            # Fix 1: Handle list format issues in solution field
            # Fix "solution": [\n    "Step 1: ...", \n    "Step 2: ...", \n    "label": 1\n  ] to correct format
            solution_pattern = r'"solution":\s*\[\s*((?:[^[\]]|\[[^[\]]*\])*)\s*\]'
            match = re.search(solution_pattern, fixed_str)

            if match:
                solution_content = match.group(1)

                # Separate solution steps and label
                lines = [line.strip() for line in solution_content.split('\n') if line.strip()]

                # Find label line
                label_line = None
                solution_steps = []

                for line in lines:
                    if line.startswith('"label"'):
                        label_line = line
                    elif line.startswith('"') and line.endswith('",'):
                        # This is a solution step
                        step = line.rstrip(',').strip('"')
                        if step:
                            solution_steps.append(step)
                    elif line.startswith('"') and not line.endswith('",'):
                        # This is the last step (no comma)
                        step = line.strip('"')
                        if step:
                            solution_steps.append(step)

                # Reconstruct JSON structure
                fixed_json = {
                    "translated_dataset_content": {
                        "solution": solution_steps,
                        "label": None
                    },
                    "translated_related_imgs": [],
                    "symbolic_definitions": []
                }

                # Extract label value
                if label_line:
                    label_match = re.search(r'"label":\s*(\d+)', label_line)
                    if label_match:
                        fixed_json["translated_dataset_content"]["label"] = int(label_match.group(1))

                return fixed_json

            # Fix 2: Try to extract JSON part
            json_start = fixed_str.find('{')
            json_end = fixed_str.rfind('}')

            if json_start != -1 and json_end != -1:
                json_part = fixed_str[json_start:json_end + 1]
                try:
                    parsed = json.loads(json_part)

                    # Check if reconstruction is needed
                    if 'solution' in parsed and isinstance(parsed['solution'], list):
                        # Reconstruct to correct format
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

        # If all fix methods fail, return error structure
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
