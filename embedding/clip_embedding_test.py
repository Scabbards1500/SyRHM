from PIL import Image
import os

# 初始化模型和处理器
from pymilvus import MilvusClient
import torch
from transformers import CLIPTokenizer, CLIPModel

model = CLIPModel.from_pretrained("D:\pretrained_model\clip-vit-base-patch32")
tokenizer = CLIPTokenizer.from_pretrained("D:\pretrained_model\clip-vit-base-patch32")
print(model)
print(tokenizer)
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

def get_image_embedding(image_path):
    image = Image.open(image_path).convert("RGB")
    inputs = processor(images=image, return_tensors="pt").to(device)
    with torch.no_grad():
        embedding = model.get_image_features(**inputs)
        embedding = embedding / embedding.norm(p=2, dim=-1, keepdim=True)  # 归一化
    return embedding.squeeze(0).cpu().numpy()



img_path = "D:\python\SymbolEvolver\embedding\clip_embedding_test.py"
print(get_image_embedding(img_path))

# def get_text_embedding(text):
#     inputs = processor(text=[text], return_tensors="pt", padding=True).to(device)
#     with torch.no_grad():
#         embedding = model.get_text_features(**inputs)
#         embedding = embedding / embedding.norm(p=2, dim=-1, keepdim=True)
#     return embedding.squeeze(0).cpu().numpy()
