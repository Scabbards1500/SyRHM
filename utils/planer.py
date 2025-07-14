import openai
import json
import os
import sys
from prompts.planner_prompt import planner_prompt
# 设置代理（根据需要启用）
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["ALL_PROXY"] = "socks5://127.0.0.1:7890"

# 设置你的 OpenAI API 密钥
client = openai.OpenAI(
    api_key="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")

PLANNER_PROMPT = planner_prompt


# def call_meme_harmful_planner(meme_input, model="gpt-4", temperature=0.2, max_tokens=1024):
#     """
#     使用 GPT-4 推理该 meme 是否有害（harmful），生成自然语言+FOL推理计划。
#     返回：一个 JSON 对象，包括 natural_plan, symbolic_plan, final_label
#     """
#
#     # 构造完整的 Prompt
#     prompt = PLANNER_PROMPT + """
#             Input:
#             symbolic_description = """ + json.dumps(meme_input["symbolic_description"], indent=2) + """
#             elements = """ + json.dumps(meme_input.get("elements", "[]")) + """
#             retrieved = """ + json.dumps(meme_input["retrieved"], indent=2) + """
#             symbolic_context = """ + meme_input["symbolic_context"] + """
#             """
#
#     response = client.chat.completions.create(
#         model=model,
#         messages=[{"role": "user", "content": prompt}],
#         temperature=temperature,
#         max_tokens=max_tokens,
#     )
#
#     output_text = response.choices[0].message.content
#     print(output_text)
#     return json.loads(output_text)
def parse_json_response(raw_text: str) -> dict:
    """
    将 GPT 返回的文本解析为 JSON。
    若解析失败，则返回带错误信息的占位字典。
    """
    try:
        cleaned = raw_text.strip()
        # 去掉 ```json ... ``` 或 ``` ... ``` 包装
        if cleaned.startswith("```"):
            cleaned = cleaned[cleaned.find('{'): cleaned.rfind('}') + 1]
        parsed = json.loads(cleaned)
        # 确保必备字段存在
        parsed.setdefault("symbolic_plan", [])
        return parsed
    except Exception as e:
        print(f"解析 GPT 输出失败: {e}")
        # 返回占位内容，防止主流程崩溃
        return {
            "symbolic_plan": [],
        }


def call_meme_harmful_planner(meme_input,
                              model: str = "gpt-4",
                              temperature: float = 0.2,
                              max_tokens: int = 1024) -> dict:
    """
    使用 GPT-4 推理 meme 是否有害，生成自然语言 + FOL 推理计划。
    返回 dict：{natural_plan, symbolic_plan, final_label}
    """

    # 1) 拼 prompt
    prompt = PLANNER_PROMPT + f"""
            Input:
            symbolic_description = {json.dumps(meme_input["symbolic_description"], indent=2, ensure_ascii=False)}
            elements = {json.dumps(meme_input.get("elements", []), ensure_ascii=False)}
            retrieved = {json.dumps(meme_input["retrieved"], indent=2, ensure_ascii=False)}
            symbolic_context = {meme_input["symbolic_context"]}
            """

    # 2) 调 GPT
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "system","content": "You are an API. Respond ONLY with a valid JSON object and nothing else."},{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        raw_text = response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI 调用错误: {e}")
        raw_text = ""  # 让解析函数处理掉

    # 3) 解析
    result = parse_json_response(raw_text)

    return result

def plan_and_save(input_path: str, output_path: str):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    output = []

    for idx, item in enumerate(data):
        print(f"\n处理项 {idx + 1}/{len(data)}")
        # 为当前 meme 生成推理计划
        result = call_meme_harmful_planner(item)

        # 构造输出项
        output_item = {
            "id": item["id"],
            "img": item["img"],
            "symbolic_description":item["symbolic_description"],
            "symbolic_plan": result["symbolic_plan"],
            "retrieved": item["retrieved"],
            "symbolic_context": item["symbolic_context"]
        }
        output.append(output_item)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n完成。保存至 {output_path}")


if __name__ == "__main__":
    input_json_path = "symbolic_input.json"
    output_json_path = "planner_output.json"
    plan_and_save(input_json_path, output_json_path)