import os
import json
import base64
import requests
import argparse


def encode_image_to_base64(image_path):
    """将本地图片编码为 base64 格式"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def generate_image_description(base64_image: str, api_key: str,
                               base_url: str = "https://ai.gileadchina.cn/gpustackrd3/v1/chat/completions") -> dict:
    """调用 Qwen2.5-VL 模型生成图片描述，返回 elements 和 description"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": "你是一名 meme 解析助手，需要提取图中文字、主要视觉元素，并用解释图片的含义,总结表达的主题。所有回答必须是 JSON，字段固定为 {elements:list[str], description:str},所有回答都用英文"
                }
            ]
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "请解析这张 meme：\n2. elements：图片所表达的相关主题\n3. description：描述这张图片"
                },
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{base64_image}"}
                }
            ]
        }
    ]

    data = {
        "seed": None,
        "stop": None,
        "temperature": 1,
        "top_p": 1,
        "max_tokens": 4096,
        "frequency_penalty": None,
        "presence_penalty": None,
        "model": "qwen2.5-vl_72b_bf16",
        "messages": messages
    }

    response = requests.post(base_url, headers=headers, data=json.dumps(data))
    if response.status_code == 200:
        result = response.json()
        response_content = result["choices"][0]["message"]["content"].strip()
        # 移除 ```json 和 ``` 标记
        if response_content.startswith("```json\n"):
            response_content = response_content[7:-3].strip()
        # 解析 JSON 字符串
        parsed_response = json.loads(response_content)
        return {
            "elements": parsed_response["elements"],
            "description": parsed_response["description"]
        }
    else:
        raise Exception(f"请求失败，状态码：{response.status_code}, 返回内容：{response.text}")


def process_json_and_add_descriptions(
        json_path: str,
        output_path: str,
        image_base_dir: str,
        api_key: str,
        base_url: str = "https://ai.gileadchina.cn/gpustackrd3/v1/chat/completions"
):
    """主函数：读取JSON，调用Qwen生成描述，输出新文件"""
    # 读取 JSON 文件
    with open(json_path, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f if line.strip()]

    count = 0

    for item in data:
        img_filename = os.path.basename(item["img"])  # 提取文件名 "70914.png"
        img_path = os.path.join(image_base_dir, img_filename)
      #  img_path = os.path.join(image_base_dir, item["image"]) mmf dataset
        if not os.path.exists(img_path):
            print(f"⚠️ 图片文件未找到：{img_path}")
            continue

        print(f"⏳ 正在处理图片：{img_path}")
        base64_img = encode_image_to_base64(img_path)
        try:
            result = generate_image_description(base64_img, api_key, base_url)
            item["elements"] = result["elements"]
            item["description"] = result["description"]
            print(f"✅ 成功生成描述：{result['description'][:200]}...")
            # 保存单个 item 到输出文件
            with open(output_path, "a", encoding="utf-8") as f:
                json.dump(item, f, ensure_ascii=False, indent=2)
                f.write("\n")
        except Exception as e:
            print(f"❌ 生成描述失败：{e}")
            item["elements"] = []
            item["description"] = ""
        count+=1
        if count>=100:
            print(f"前{count}个已经处理完")
            break

    print(f"🎉 所有处理完成，结果已保存至：{output_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input_jsonl")
    ap.add_argument("--img_dir")
    ap.add_argument("--output_jsonl")
    ap.add_argument("--api_key", default="gpustack_64805edbe6790aa3_3ec197b7e68eee3159ccf0d334f38fcf")
    args = ap.parse_args()

    process_json_and_add_descriptions(
        json_path=args.input_jsonl,
        output_path=args.output_jsonl,
        image_base_dir=args.img_dir,
        api_key=args.api_key
    )