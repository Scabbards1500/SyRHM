import torch
from transformers import CLIPTokenizer,CLIPModel,CLIPImageProcessor
from PIL import Image

model = CLIPModel.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
tokenizer = CLIPTokenizer.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
image_processor = CLIPImageProcessor.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")

print(model)
print(tokenizer)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
model.eval()



def encode_img(img_path):
    with torch.no_grad():
        # 打开图片文件
        # 如果图片不是RGB格式，使用convert转换格式
        raw_image = Image.open(img_path).convert('RGB')
        processed = image_processor(raw_image, return_tensors="pt")
        processed_image = processed["pixel_values"].to(device)
        # 生成图片的向量
        image_features = model.get_image_features(processed_image)
        # 特征归一化
        image_features /= image_features.norm(dim=-1, keepdim=True)
        # 以列表形式返回向量
        return image_features.squeeze().tolist()


def encode_text(text_input):
    if isinstance(text_input, str):
        text_input = [text_input]
    with torch.no_grad():
        inputs = tokenizer(text_input, return_tensors="pt", padding=True, truncation=True).to(device)
        # 生成文本的向量
        text_features = model.get_text_features(**inputs)
        text_features /= text_features.norm(dim=-1, keepdim=True)
        return text_features.cpu().numpy().tolist()


if __name__ == '__main__':
    img_path ="../test_imgs/98426.png"
    text = "what do you call a black guy in a tree with a briefcase ... a black guy with briefcase"
    print(encode_img(img_path))
    print(encode_text(text))

