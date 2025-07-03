import json
import os
from pymilvus import MilvusClient, FieldSchema, CollectionSchema, DataType
import torch
from transformers import CLIPTokenizer, CLIPModel, CLIPImageProcessor
from PIL import Image

# ✅ 用这个替代你之前的导入

# 模型路径
model = CLIPModel.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
tokenizer = CLIPTokenizer.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")
image_processor = CLIPImageProcessor.from_pretrained("/AIRvePFS/dair/workspace/models/clip-vit-base-patch32/")

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
model.eval()

COLLECTION_NAME = "demo_collection"
DIMENSION = 512
client = MilvusClient("milvus_demo.db")


# 编码图片
def encode_img(img_path):
    with torch.no_grad():
        raw_image = Image.open(img_path).convert('RGB')
        processed = image_processor(raw_image, return_tensors="pt")
        processed_image = processed["pixel_values"].to(device)
        image_features = model.get_image_features(processed_image)
        image_features /= image_features.norm(dim=-1, keepdim=True)
        return image_features.squeeze().tolist()


# 编码文本
def encode_text(text_input):
    if isinstance(text_input, str):
        text_input = [text_input]
    with torch.no_grad():
        inputs = tokenizer(text_input, return_tensors="pt", padding=True, truncation=True).to(device)
        text_features = model.get_text_features(**inputs)
        text_features /= text_features.norm(dim=-1, keepdim=True)
        return text_features.cpu().numpy().tolist()


# 创建集合
from pymilvus import FieldSchema, CollectionSchema


def create_collection():
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)

    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=DIMENSION),
        FieldSchema(name="image_path", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=1024),
        # 可选的 label 字段，如果你需要
        # FieldSchema(name="label", dtype=DataType.INT64)
    ]

    schema = CollectionSchema(fields=fields, description="Image-text embedding collection")

    client.create_collection(
        collection_name=COLLECTION_NAME,
        schema=schema,
        consistency_level="Strong",
        # dimension=DIMENSION,  # 仍需提供维度用于向量初始化
        # metric_type="COSINE"
    )

    print("✅ Collection created.")


# 插入向量
def insert_vector(embedding, metadata):
    entity = {
        "id": int(metadata["id"]),
        "embedding": embedding,
        "image_path": metadata["image_path"],
        "text": metadata["text"]
    }
    res = client.insert(
        collection_name=COLLECTION_NAME,
        data=[entity]
    )
    # 对于新版本的 pymilvus，高层客户端 insert 可能不返回主键
    if isinstance(res, dict) and "primary_keys" in res:
        return res["primary_keys"][0]
    else:
        print(f"✅ Inserted vector with ID: {entity['id']}")
        return entity["id"]  # fallback：直接返回插入时的 id


# 搜索向量
def search_vector(query_vector, top_k=5):
    results = client.search(
        collection_name=COLLECTION_NAME,
        data=[query_vector],
        limit=top_k,
        output_fields=["id", "text", "image_path"]
    )
    return results[0]


def create_index(collection_name):
    index_params = client.prepare_index_params()
    index_params.add_index(
        index_name="IVF_FLAT",
        # 指定创建索引的字段
        field_name="embedding",
        index_type="IVF_FLAT",
        metric_type="COSINE",
        params={"nlist": 512}
    )
    client.create_index(
        collection_name=collection_name,
        index_params=index_params
    )
    print("✅ Index created.")


# 从 JSONL 批量导入
def insert_from_jsonl(jsonl_path, img_base_path="./"):
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            img_path = os.path.join(img_base_path, item["img"].replace("\\", "/"))
            text = item["text"]
            img_id = item["id"]
            try:
                img_vec = encode_img(img_path)
                insert_vector(
                    embedding=img_vec,
                    metadata={
                        "id": img_id,
                        "image_path": img_path,
                        "text": text,
                        # "label": item.get("label", 0)
                    }
                )
                print(f"✅ Inserted ID {img_id}")
            except Exception as e:
                print(f"❌ Error inserting ID {img_id}: {e}")


# 文本查询
def query_by_text(text_query, top_k=5):
    vec = encode_text(text_query)[0]
    results = search_vector(vec, top_k=top_k)
    for res in results:
        score = res.score  # ✅ 使用属性访问
        meta = res.entity  # ✅ 这是你插入时的 metadata 字典
        print(f"🔍 Score: {score:.4f}, ID: {meta['id']}, Text: {meta['text']}, Image Path: {meta['image_path']}")


# 入口
if __name__ == '__main__':
    create_collection()
    jsonl_path = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/train.jsonl"
    image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset"
    insert_from_jsonl(jsonl_path, img_base_path=image_folder)
    create_index(COLLECTION_NAME)
    query_by_text("cute dog")
