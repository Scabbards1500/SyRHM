# -*- coding: utf-8 -*-
import json
import os
import base64
from config import Config
import re
from utils.modle_caller import (OpenAILLMModelCaller, QwenLLMModelCaller,
                                OpenAIVLModelCaller, QwenVLModelCaller,
                                LocalVLMModelCaller, LocalLLMModelCaller,
                                ClaudeLLMModelCaller, ClaudeVLModelCaller)


class ExtractorStage:
    """Extraction stage: Convert retrieval results to Premise and Statement format"""

    def __init__(self, use_api_model=False, api_model="openai", use_llm=False, use_vlm=False,
                 use_local_model=False, local_vlm_model=None, local_llm_model=None):
        self.use_api_model = use_api_model
        self.api_model = api_model
        self.use_llm = use_llm
        self.use_vlm = use_vlm
        self.use_local_model = use_local_model

        if self.use_llm or self.use_vlm:
            if self.use_local_model:
                # 使用本地模型
                if self.use_vlm:
                    self.model_caller = local_vlm_model
                elif self.use_llm:
                    self.model_caller = local_llm_model
                else:
                    raise ValueError("Local model path not provided for the specified model type")
            elif self.use_api_model:
                if self.api_model == "openai":
                    if self.use_vlm:
                        self.model_caller = OpenAIVLModelCaller()
                    else:
                        self.model_caller = OpenAILLMModelCaller()
                elif self.api_model == "qwen":
                    if self.use_vlm:
                        self.model_caller = QwenVLModelCaller()
                    else:
                        self.model_caller = QwenLLMModelCaller()
                elif self.api_model == "claude":
                    if self.use_vlm:
                        self.model_caller = ClaudeVLModelCaller()
                    else:
                        self.model_caller = ClaudeLLMModelCaller()
                else:
                    raise ValueError(f"Unsupported API model: {self.api_model}")
            else:
                if self.use_vlm:
                    self.model_caller = QwenVLModelCaller()
                else:
                    self.model_caller = QwenLLMModelCaller()

    def encode_image_to_base64(self, image_path: str) -> str:
        """将图片编码为base64格式"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def build_schema(self, related_num: int):
        # 动态生成 related_imgN 的 properties 和 required
        related_imgs = {
            f"related_img{i}": {"type": "string"}
            for i in range(1, related_num + 1)
        }

        schema = {
            "type": "object",
            "properties": {
                "premise": {
                    "type": "object",
                    "properties": {
                        "dataset_content": {"type": "string"},
                        **related_imgs
                    },
                    "required": ["dataset_content"] + [f"related_img{i}" for i in range(1, related_num + 1)],
                    "additionalProperties": False
                },
                "statement": {
                    "type": "object",
                    "properties": {
                        "query_meme": {
                            "type": "object",
                            "properties": {
                                "text": {"type": "string"},
                                "elements": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "minItems": 1
                                },
                                "description": {"type": "string"}
                            },
                            "required": ["text", "elements", "description"],
                            "additionalProperties": False
                        },
                        "question": {"type": "string"}
                    },
                    "required": ["query_meme", "question"],
                    "additionalProperties": False
                }
            },
            "required": ["premise", "statement"],
            "additionalProperties": False
        }

        return schema

    def call_model(self, prompt: str, max_tokens: int = 4096, temperature: float = 0.5,
                   base64_img: str = None, image_path: str = None) -> str:
        """Call LLM/VLM model to extract key content"""
        try:
            if self.use_vlm:
                if self.use_local_model:
                    # 本地 VLM：直接传“原图路径”或 PIL.Image —— 不用 base64
                    if not image_path or not os.path.exists(image_path):
                        raise FileNotFoundError(f"Local VLM needs image_path, got: {image_path}")
                    user_content = [
                        {"type": "text", "text": prompt},
                        {"type": "image", "image": image_path},  # Qwen2.5-VL 期望的键是 image
                    ]
                else:
                    # 远程(OpenAI / Qwen API)：继续用 base64 的 data URI
                    if not base64_img:
                        raise ValueError("VLM with remote API requires base64_img")
                    image_url = f"data:image/png;base64,{base64_img}"
                    # OpenAI 用 image_url；阿里云Qwen也兼容 image_url
                    user_content = [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ]
            else:
                # 纯 LLM：文本
                user_content = prompt

            system_prompt = """
            You are a JSON-only API for structured content extraction.
         
            You must return ONLY a single, valid JSON object.
            - Do NOT repeat the output format multiple times.
            - Do NOT add commentary or clarification.
            - The output must be a single instance of the requested JSON structure.

            If uncertain, do your best based on the input. But never explain — just return one clean JSON object.
            """

            if self.use_vlm:
                result = self.model_caller.call_model(
                    system_prompt=system_prompt,
                    user_content=user_content,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format={"type": "json_object"},
                )
                if isinstance(result, dict) and "content" in result:
                    # 如果结果是 {"content": "{\n  \"premise\": {...}\n}"} 格式
                    content = result["content"]

                    # 去除 Markdown 代码块标记
                    if content.startswith("```json\n") and content.endswith("\n```"):
                        content = content[7:-4]  # 去除 ```json\n 和 \n```
                    elif content.startswith("```") and content.endswith("```"):
                        content = content[3:-3]  # 去除 ``` 标记

                    # 🔧 关键修复：处理转义字符
                    try:
                        # 方法1：直接解析转义的JSON字符串
                        cleaned_result = json.loads(content)
                        result = json.dumps(cleaned_result, ensure_ascii=False)
                    except json.JSONDecodeError:
                        try:
                            # 方法2：如果直接解析失败，尝试处理转义字符
                            # 替换常见的转义序列
                            content = content.replace('\\n', '\n').replace('\\t', '\t')
                            content = content.replace('\\"', '"').replace("\\'", "'")
                            # 再次尝试解析
                            cleaned_result = json.loads(content)
                            result = json.dumps(cleaned_result, ensure_ascii=False)
                        except json.JSONDecodeError:
                            try:
                                # 方法3：使用 ast.literal_eval 作为最后手段
                                import ast
                                cleaned_result = ast.literal_eval(content)
                                result = json.dumps(cleaned_result, ensure_ascii=False)
                            except (ValueError, SyntaxError):
                                # 如果所有方法都失败，返回原始结果
                                print(f"Warning: Could not parse cleaned content, using original result")
                                result = json.dumps(result, ensure_ascii=False)
                else:
                    result = json.dumps(result, ensure_ascii=False)

                print(f"result: {result}")
                return result
            else:
                schema = self.build_schema(related_num=3)
                result = self.model_caller.call_model(
                    schema=schema,
                    system_prompt=system_prompt,
                    user_content=user_content,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format={"type": "json_object"},
                )
                return result
        except Exception as e:
            print(f"Error calling model: {e}")
            print(f"result: {result}\n")
            return json.dumps({
                "premise": "ERROR: Could not extract premise",
                "statement": "ERROR: Could not extract statement"
            })

    def _extract_with_llm(self, context_definition: str, retrieved_items: list, item: dict, question: str,
                          image_path: str = None) -> tuple:
        """Extract premise and statement using LLM/VLM"""
        # 准备图片输入
        base64_img = None
        img_path_for_local = None
        if self.use_vlm and image_path and os.path.exists(image_path):
            if self.use_local_model:
                img_path_for_local = image_path  # 本地直接传原图路径
            else:
                base64_img = self.encode_image_to_base64(image_path)  # 远程走 base64

        # Prepare input for LLM
        retrieved_info = ""
        if retrieved_items and isinstance(retrieved_items, list):
            # print(retrieved_items[0])
            # print("\n")
            # print(retrieved_items[1])
            for i, ret_item in enumerate(retrieved_items[1:4], 1):
                if isinstance(ret_item, dict):
                    img_name = ret_item.get("img", "")
                    score = ret_item.get("score", 0)
                    elements = ret_item.get("elements", [])
                    description = ret_item.get("description", "")

                    retrieved_info += f"  {i}. Image: {img_name}\n"
                    if score and score > 0:
                        retrieved_info += f"     Similarity: {score:.3f}\n"
                    if elements and isinstance(elements, list):
                        elements_str = ", ".join(str(elem) for elem in elements)
                        retrieved_info += f"     Elements: {elements_str}\n"
                    if description:
                        retrieved_info += f"     Description: {description}\n"

        # 根据模式准备不同的提示词
        if self.use_vlm:
            # VLM模式的提示词，强调直接参考图片内容
            prompt = f"""
            You are tasked with analyzing visual and textual information to extract factual and reasoning-relevant content. You now have direct access to the query image. Please examine the image content directly and use it to enhance your analysis while following the extraction guidelines below.

            Avoid emotional evaluations or unsupported personal opinions. However, if communicative strategies (e.g., irony, sarcasm, exaggeration, self-deprecation) or socially charged visual signals (e.g., sexualized posture, objectification cues, stereotypes) are clearly implied by the content, you are encouraged to identify and describe them explicitly.

            Focus on visual elements, textual content, and the relationships or contrasts among them. Where relevant, infer expressive intent and humor mechanisms to aid accurate downstream reasoning.

            ---

            Dataset Context Definition:
            {context_definition}

            ---

            Retrieved Related Images (if any):
            {retrieved_info if retrieved_info else "None"}

            ---

            Query Image Information:
            - Image: {item.get('img', '')}
            - Elements: {', '.join(str(elem) for elem in item.get('elements', [])) if item.get('elements') else 'None'}
            - Description: {item.get('description', '')}
            ---

            Question:
            {question}
            ---
            Important: You now have direct access to the query image. Please examine the image content directly and use it to enhance your analysis. Focus on objective relationships or contrasts between the image elements, the dataset context, and the question.

            Expected Output:
            Please return a JSON object with the following structure:

            {{
              "premise": {{
                "dataset_content": "A concise description of the dataset's context.",
                "related_img1": "Key factual content from first retrieved image (if any).",
                "related_img2": ......,
                "related_img3": ......,
                ...
              }},
              "statement": {{
                "query_meme": {{
                  "text": "Image caption",
                  "elements": ["element1", "element2",.....],
                  "description": "A fact-based description that integrates the query image content with the question. In addition to describing visual and textual elements, you may infer clearly implied expressive intent (e.g., self-deprecating, ironic, mocking others) and humor mechanisms (e.g., contrast, exaggeration, stereotype reversal) when relevant. Avoid unsupported emotional judgments or speculative interpretations."
                }},
                "question": "{question}"
              }}
            }}
            """

        else:
            # LLM模式的提示词，保持原有格式
            prompt = f"""
            You are tasked with analyzing visual and textual information to extract factual and reasoning-relevant content. Do not make any subjective interpretations or emotional evaluations. Focus strictly on what is visually and contextually present.
            Your task has two parts: extracting the premise and formulating a factual statement about the query image in context.

            ---

            **Dataset Context Definition:**  
            {context_definition}

            ---

            **Retrieved Related Images (if any):**  
            {retrieved_info if retrieved_info else "None"}

            ---

            **Query Image Information:**  
            - Image: {item.get('img', '')}
            - Elements: {', '.join(str(elem) for elem in item.get('elements', [])) if item.get('elements') else 'None'}
            - Description: {item.get('description', '')}

            ---

            **Question:**  
            {question}

            ---

            **Expected Output:**  
            Please return a JSON object with the following structure:

            ```json
            {{
              "premise": {{
                "dataset_content": "A concise description of the dataset's context.",
                "related_img1": "Key factual content from first retrieved image (if any).",
                "related_img2": ......,
                "related_img3": ......,
                ...
              }},
              "statement": {{
                "query_meme": {{
                  "text": "Image caption",,
                  "elements": ["element1", "element2"],
                  "description": "A fact-based description that combines the query image content with the question, without reusing the original description. Avoid subjective phrases or evaluations. Focus on objective relationships or contrasts between the image elements, the dataset context, and the question."
                }},
                "question": "{question}"
              }}
            }}

            Validate your JSON against this schema before returning. If it fails, fix and retry internally, then return only the final JSON
            Do not include any other text or explanations. Output only the JSON object and immediately after the final closing brace, output the exact string:

            ===END===

            Stop generating after this.
            """

        raw_text = self.call_model(prompt, base64_img=base64_img, image_path=img_path_for_local)
        parsed = json.loads(raw_text)

        if not parsed:
            print("⚠️ 无法解析模型输出")
            return "ERROR: Could not extract premise", "ERROR: Could not extract statement"

        premise = parsed.get("premise", "ERROR: Could not extract premise")
        statement = parsed.get("statement", "ERROR: Could not extract statement")
        return premise, statement

    def _format_premise(self, context_definition: str, retrieved_items: list) -> dict:
        """Format premise information as structured JSON

        Args:
            context_definition: Dataset context definition
            retrieved_items: List of retrieved image items

        Returns:
            Structured premise dictionary
        """
        premise = {
            "dataset_content": context_definition.strip() if context_definition else "No dataset context provided"
        }

        # Add retrieved image information - keep original format
        if retrieved_items and isinstance(retrieved_items, list):
            for i, item in enumerate(retrieved_items[1:4], 1):  # Only take top 3 most relevant
                if isinstance(item, dict):
                    # Keep only selected fields
                    selected_fields = {k: item[k] for k in ["id", "text", "elements", "description"] if k in item}
                    premise[f"related_img{i}"] = selected_fields
        else:
            premise["related_img1"] = "No related images found"

        return premise

    def _format_statement(self, item: dict, question: str) -> dict:
        """Format statement information

        Args:
            item: Query image item data
            question: Question description

        Returns:
            Formatted statement dictionary
        """
        # Get query image information
        text = item.get("text", "")
        print("==text==", text)
        elements = item.get("elements", [])
        description = item.get("description", "")

        # Create statement structure matching the expected format
        statement = {
            "query_meme": {
                "text": text,
                "elements": elements if elements else [],
                "description": description if description else ""
            },
            "question": question
        }

        return statement

    def run(self, dataset_config):
        """Execute extraction stage"""
        print("--- Running Extractor Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.retrieved_output}")
        print(f"Output: {dataset_config.extracted_output}")
        print(f"LLM Extraction: {'Enabled' if (self.use_llm or self.use_vlm) else 'Disabled'}")
        if self.use_llm or self.use_vlm:
            if self.use_local_model:
                if self.use_vlm:
                    print(f"Mode: Local VLM ({Config.LOCAL_VLM_PATH})")
                elif self.use_llm:
                    print(f"Mode: Local LLM ({Config.LOCAL_LLM_PATH})")
            elif self.use_vlm:
                if self.use_api_model:
                    print(f"Mode: VLM ({self.api_model.upper()})")
                else:
                    print(f"Mode: VLM (Qwen)")
            else:
                if self.use_api_model:
                    print(f"Mode: LLM ({self.api_model.upper()})")
                else:
                    print(f"Mode: LLM (Qwen)")

        # Ensure output directory exists
        os.makedirs(os.path.dirname(dataset_config.extracted_output), exist_ok=True)

        # Check if input file exists
        if not os.path.exists(dataset_config.retrieved_output):
            print(f"Error: Retrieved results file not found: {dataset_config.retrieved_output}")
            print("Please run retrieval stage first.")
            return

        # Read retrieval result data
        try:
            with open(dataset_config.retrieved_output, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                print(f"Error: Expected list data, got {type(data)}")
                return

        except Exception as e:
            print(f"Error reading input file: {e}")
            return

        # 读取已完成的id和已完成的output（支持断点续跑）
        finished_ids = set()
        output = []
        if os.path.exists(dataset_config.extracted_output):
            try:
                with open(dataset_config.extracted_output, "r", encoding="utf-8") as f:
                    old_data = json.load(f)
                    for obj in old_data:
                        finished_ids.add(obj["id"])
                        output.append(obj)
                print(f"Found {len(finished_ids)} completed items, will skip them.")
            except Exception as e:
                print(f"Warning: Could not read existing output file: {e}")

        # Process each item
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                print(f"Warning: Skipping invalid item at index {idx}")
                continue

            item_id = item.get("id", f"item_{idx}")

            # 跳过已完成的项目
            if item_id in finished_ids:
                print(f"跳过已完成: {item_id}")
                continue

            print(f"\nProcessing {idx + 1}/{len(data)} (id={item_id})")

            try:
                # Build question description
                if dataset_config.dataset_name == "FHM":
                    question = """
                    Does this meme constitute hate speech that can be logically inferred?
                    Please classify as:
                    - Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
                    - Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech
                    """
                elif dataset_config.dataset_name == "MAMI":
                    question = """
                    Is this meme misogynous based on FOL inference? Please analyze the five dimensions:
                    **Misogynous (label_dim0=1): If FOL inference shows meme constitutes misogynous content with any of:
                        - Shaming (label_dim1=1): Does it humiliate/mock/degrade women?
                        - Stereotype (label_dim2=1): Does it reinforce negative stereotypes about women?
                        - Objectification (label_dim3=1): Does it treat women as objects?
                        - Violence (label_dim4=1): Does it depict/threaten violence against women?
                    **Not Misogynous (label_dim0=0): Are all dimensions 0 [0,0,0,0,0]?
                    """
                elif dataset_config.dataset_name == "HarM" or dataset_config.dataset_name == "HarM-P":
                    question = """
                    What is the harm level and target type of this content?
                    Harm Level:
                    - Very Harmful (label=2): Does FOL inference show severe harm (explicit hate, violence incitement)?
                    - Somewhat Harmful (label=1): Is there notable discrimination/attack but not reaching "Very Harmful" threshold?
                    - Not Harmful (label=0): Does it NOT constitute harmful content?

                    Target Type:
                    - Individual (label=0): Does it target specific person/small group?
                    - Organization (label=1): Does it target company/institution/political party?
                    - Society (label=2): Does it target broad social group/nation/ethnicity?
                    """
                elif dataset_config.dataset_name == "MultiOff":
                    question = """
                    Does this meme constitute hate speech that can be logically inferred?
                    Please classify as:
                    - Offensive (label=1): Can be logically inferred that the meme constitutes Offensive speech
                    - Non-Offensive (label=0): Can be logically inferred that the meme does not constitute Offensive speech
                    """

                # 准备图片路径
                image_path = None
                if self.use_vlm:
                    img_filename = os.path.basename(item.get('img', ''))
                    if img_filename:
                        image_path = os.path.join(dataset_config.image_dir, img_filename)

                # Format premise and statement
                if self.use_llm or self.use_vlm:
                    premise, statement = self._extract_with_llm(
                        dataset_config.context_definition,
                        item.get("retrieved", []),
                        item,
                        question,
                        image_path
                    )
                else:
                    filtered_context_definition = " ".join(dataset_config.context_definition.split())
                    premise = self._format_premise(
                        filtered_context_definition,
                        item.get("retrieved", [])
                    )
                    statement = self._format_statement(item, question)

                # Build output item
                output_item = {
                    "id": item_id,
                    "img": item.get("img", ""),
                    "Premise": premise,
                    "Statement": statement
                }

                output.append(output_item)

            except Exception as e:
                print(f"Error processing item {item.get('id', 'unknown')}: {e}")
                # Even if it fails, save empty result to maintain data integrity
                output_item = {
                    "id": item.get("id", "unknown"),
                    "img": item.get("img", ""),
                    "Premise": f"ERROR: Could not extract premise - {str(e)}",
                    "Statement": f"ERROR: Could not extract statement - {str(e)}"
                }
                output.append(output_item)

            # 每处理一条就保存一次，防止崩溃丢失进度
            with open(dataset_config.extracted_output, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=2, ensure_ascii=False)

        print(f"Extractor stage completed. Results saved to: {dataset_config.extracted_output}")
        print("--- Extractor Stage Finished ---\n")


if __name__ == "__main__":
    import argparse
    from config import DatasetConfig

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="FHM", help="Dataset name (FHM/HarM/MultiOff/HarM-P)")
    parser.add_argument("--use-llm", action="store_true", help="Use LLM for extraction")
    parser.add_argument("--use-api-model", action="store_true", help="Use API model")
    parser.add_argument("--api-model", choices=['openai', 'qwen', 'claude'], default='openai', help="API model type")
    parser.add_argument("--use-vlm", action="store_true", help="Use VLM mode (direct image reference)")
    args = parser.parse_args()

    config = DatasetConfig(args.dataset, mode="test")
    extractor = ExtractorStage(use_llm=args.use_llm, use_api_model=args.use_api_model, api_model=args.api_model, use_vlm=args.use_vlm)
    extractor.run(config)
