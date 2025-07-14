import json
import os
from pymilvus import MilvusClient, FieldSchema, CollectionSchema, DataType
import torch
from transformers import CLIPModel, CLIPImageProcessor, CLIPTokenizer
from PIL import Image

# ✅ 用这个替代你之前的导入

# 模型路径
model = CLIPModel.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
tokenizer = CLIPTokenizer.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
image_processor = CLIPImageProcessor.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
model.eval()




# clip encoder----------------------------------------------------------#
# 编码图片
def encode_img(img_path):
    with torch.no_grad():
        raw_image = Image.open(img_path).convert('RGB')
        processed = image_processor(raw_image, return_tensors="pt")
        processed_image = processed["pixel_values"].to(device)
        image_features = model.get_image_features(processed_image)
        image_features /= image_features.norm(dim=-1, keepdim=True)
        return image_features.squeeze().tolist()


# ✅ 新增：构造增强后的文本表示
def build_enhanced_text(item, weight_elements=1.0, weight_description=1.0):
    base_text = item.get("text", "")
    elements = item.get("elements", [])
    description = item.get("description", "")

    elements_text = "Elements: " + ", ".join(elements) if elements else ""
    description_text = "Description: " + description if description else ""

    # 简单加权重复：例如元素权重为2，就把它重复两次
    enhanced_text = base_text
    enhanced_text += (" " + elements_text) * int(weight_elements)
    enhanced_text += (" " + description_text) * int(weight_description)
    return enhanced_text.strip()


# 编码文本
def encode_text(text_input):
    if isinstance(text_input, str):
        text_input = [text_input]
    with torch.no_grad():
        inputs = tokenizer(text_input, return_tensors="pt", padding=True, truncation=True).to(device)
        text_features = model.get_text_features(**inputs)
        text_features /= text_features.norm(dim=-1, keepdim=True)
        return text_features.cpu().numpy().tolist()


def encode_image_text(img_path, text_input, alpha=0.5):
    """联合编码图像和文本"""
    img_emb = torch.tensor(encode_img(img_path)).to(device)
    txt_emb = torch.tensor(encode_text(text_input)[0]).to(device)

    # 简单平均融合（可以用加权、MLP等替代）
    combined = alpha * img_emb + (1 - alpha) * txt_emb
    combined /= combined.norm()  # 归一化
    return combined.cpu().numpy().tolist()
