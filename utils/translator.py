# -*- coding: utf-8 -*-
import json
import os
import time
import openai
from prompts.translator_prompt import translator_prompt
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["ALL_PROXY"] = "socks5://127.0.0.1:7890"
# 配置 OpenAI 客户端
client = openai.OpenAI(api_key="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")

# 加载翻译器提示
TRANSLATOR_PROMPT = translator_prompt

def call_gpt(prompt: str, model: str = "gpt-4", max_tokens: int = 1024, temperature: float = 0.1) -> str:
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI 调用错误: {e}")
        return json.dumps({
            "symbol_definition": ["ERROR: Could not parse output"],
            "symbolic_logic": []
        })

def generate_symbolic_description(entry: dict) -> dict:
    input_text = f"[Text]\n{entry['text']}\n\n[Description]\n{entry['description']}\n\n[Elements]\n{entry['elements']}"
    prompt = TRANSLATOR_PROMPT + f"\n\n[Input]\n{input_text}\n\n[Output]"
    gpt_output = call_gpt(prompt)
    try:
        cleaned = gpt_output.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[cleaned.find('{'):cleaned.rfind('}') + 1]
        parsed = json.loads(cleaned)
        parsed.setdefault("symbol_definition", [])
        parsed.setdefault("symbolic_logic", [])
        return parsed
    except Exception as e:
        print(f"解析 GPT 输出失败: {e}")
        return {
            "symbol_definition": ["ERROR: Could not parse output"],
            "symbolic_logic": []
        }
def generate_symbolic_context(entry: str) -> str:
    input_text = f"[Definition]\n{entry}"
    prompt = TRANSLATOR_PROMPT + f"\n\n[Input]\n{input_text}\n\n[Output]"
    gpt_output = call_gpt(prompt)
    return gpt_output
def translate_and_save(input_path: str, output_path: str, context_definition: str):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 生成 symbolic_context
    symbolic_context = generate_symbolic_context(context_definition)
    output = []

    for idx, item in enumerate(data):
        print(f"\n处理项 {idx + 1}/{len(data)}")
        retrieved = []
        for r in item.get("retrieved", []):
            symbolic_desc = generate_symbolic_description(r)
            retrieved.append({
                **r,
                "symbolic_description": {
                    "symbol_definition": symbolic_desc["symbol_definition"],
                    "symbolic_logic": symbolic_desc["symbolic_logic"]
                }
            })
            time.sleep(1.5)  # 限速

        output.append({
            "id": item["id"],
            "img": item["img"],
            "retrieved": retrieved,
            "symbolic_context": symbolic_context
        })

        # 定期保存
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

    # 最终保存
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\n完成。保存至 {output_path}")

if __name__ == "__main__":
    input_json_path = "retrieved_results.json"
    output_json_path = "symbolic_output.json"
    FHM_context = """
        A direct or indirect attack on people based on characteristics, 
        including ethnicity, race, nationality, immigration status, religion, caste, sex, gender identity, sexual orientation,
         and disability or disease. We define attack as violent or dehumanizing 
         (comparing people to non-human things, e.g. animals) speech, statements of inferiority, 
         and calls for exclusion or segregation. Mocking hate crime is also considered hate speech.
        """

    MAMI_context = """
        meme is misogynous if it conceptually describes an offensive, sexist, or hateful scene 
        (weak or strong, implicitly or cexplicitly) having as target a woman or a group of women. 
        Misogyny can be expressed in the form of shaming, stereotype, objectification, and/or violence.
        """

    HarM_context = """
        Multi-modal unit consisting of an image and an embedded text that has the potential 
        to cause harm to an individual, an organization, a community, or society
        """
    context_definition = FHM_context
    translate_and_save(input_json_path, output_json_path, context_definition)