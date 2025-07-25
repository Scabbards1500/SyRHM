import json
import os
from pymilvus import MilvusClient, FieldSchema, CollectionSchema, DataType
import torch
from transformers import CLIPModel, CLIPImageProcessor, CLIPTokenizer
from PIL import Image
from embedding.clip_embedding import encode_text, encode_img, encode_image_text, build_enhanced_text

COLLECTION_NAME = "demo_collection"
DIMENSION = 512
client = MilvusClient("milvus_demo.db")


def create_collection():
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)  # 确保删除旧 schema 的 collection

    fields = [
        FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=128, is_primary=True, auto_id=False),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=DIMENSION),
        FieldSchema(name="image_path", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=1024),
        FieldSchema(name="description", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="elements", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="label", dtype=DataType.VARCHAR, max_length=1024)  # 多标签字符串
    ]

    schema = CollectionSchema(fields=fields, description="Image-text embedding collection")

    client.create_collection(
        collection_name=COLLECTION_NAME,
        schema=schema,
        consistency_level="Strong"
    )
    print("✅ Collection created.")


# 插入向量
def insert_vector(embedding, metadata):
    entity = {
        "id": metadata["id"],
        "embedding": embedding,
        "image_path": metadata["image_path"],
        "text": metadata["text"],
        "description": metadata["description"],
        "elements": ", ".join(metadata.get("elements", [])),
        "label": ", ".join(str(l) for l in metadata.get("label", []))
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
        output_fields=["id", "text", "image_path", "label", "description", "elements"]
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


def insert_from_json2(json_path=None, single_meme=None, img_base_path="./", weight_elements=1.0,
                      weight_description=1.0):
    """
    插入 meme 数据到 Milvus。
    - 如果提供 json_path，则批量插入。
    - 如果提供 single_meme，则插入单条记录。
    """
    if single_meme:
        data = [single_meme]
    elif json_path:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        raise ValueError("Either 'json_path' or 'single_meme' must be provided.")

    for item in data:
        try:
            img_id = str(item["id"])
            img_path = os.path.join(img_base_path, item["img"].replace("\\", "/").replace("img/",""))
            print("img_path",img_path)

            # 👇 修复 label 类型为非列表的情况
            img_label = item.get("label", [])
            if not isinstance(img_label, list):
                img_label = [img_label]

            enhanced_text = build_enhanced_text(item, weight_elements, weight_description)
            img_vec = encode_image_text(img_path, enhanced_text)

            insert_vector(
                embedding=img_vec,
                metadata={
                    "id": img_id,
                    "image_path": img_path,
                    "text": item.get("text", ""),
                    "description": item.get("description", ""),
                    "label": img_label,
                    "elements": item.get("elements", []),
                }
            )
            print(f"✅ Inserted ID {img_id}")
        except Exception as e:
            print(f"❌ Error inserting ID {item.get('id', 'N/A')}: {e}")


# 文本查询
def query_by_text(text_query, top_k=5):
    vec = encode_text(text_query)[0]
    results = search_vector(vec, top_k=top_k)
    output = []
    for res in results:
        score = res.score
        meta = res.entity
        output.append({
            "score": round(score, 4),
            "id": meta["id"],
            "text": meta["text"],
            "image_path": meta["image_path"]

        })
        print(f"🔍 Score: {score:.4f}, ID: {meta['id']}, Text: {meta['text']}, Image Path: {meta['image_path']}")
    return output


# 文本和图像查询
def query_by_image_text(img_path, text_input, top_k=5):
    vec = encode_image_text(img_path, text_input)
    results = search_vector(vec, top_k=top_k)
    output = []
    for res in results:
        score = res.score
        meta = res.entity
        output.append({
            "score": round(score, 4),
            "id": meta["id"],
            "text": meta["text"],
            "image_path": meta["image_path"]
        })
        print(f"🧠 Score: {score:.4f}, ID: {meta['id']}, Text: {meta['text']}, Image Path: {meta['image_path']}")
    return output


def query_by_image_text2(img_path, text, elements=None, description=None, top_k=5,
                         weight_elements=1.0, weight_description=1.0):
    # 拼接临时的 item dict 来复用 build_enhanced_text
    dummy_item = {
        "text": text,
        "elements": elements or [],
        "description": description or ""
    }
    enhanced_text = build_enhanced_text(dummy_item, weight_elements, weight_description)
    vec = encode_image_text(img_path, enhanced_text)
    results = search_vector(vec, top_k=top_k)
    output = []
    for res in results:
        score = res.score
        meta = res.entity
        output.append({
            "score": round(score, 4),
            "id": meta["id"],
            "text": meta["text"],
            "label": meta["label"],
            "description": meta.get("description", ""),
            "elements": meta["elements"],
            "image_path": meta["image_path"]
        })
        print(
            f"🧠 Score: {score:.4f}, ID: {meta['id']}, label:{meta['label']}, Text: {meta['text']},Elements: {meta['elements']},Description: {meta['description']}, Image Path: {meta['image_path']}")
    return output


# 入口
if __name__ == '__main__':
    create_collection()
    # jsonl_path = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/train.jsonl"
    # image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset"
    # insert_from_jsonl(jsonl_path, img_base_path=image_folder)
    # create_index(COLLECTION_NAME)
    # print("text")
    # query_by_text("two black men")
    # print("img_text")
    # query_by_image_text("/home/hanlingwang/PythonProject/SymbolEvolver/dataset/img/42953.png",
    #                     "its their character not their color that matters")

    jsonl_path = "../output/FHM/FHM_parsered.json"
    image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/FHM"

    # jsonl_path = "../output/HarM/HarM_parsered.json"
    # image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/HarM/img"

    # jsonl_path = "../output/MAMI/MAMI_parsered.json"
    # image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/MAMI/img"

    # ✅ 插入时使用加权（可调整）
    insert_from_json2(jsonl_path, img_base_path=image_folder, weight_elements=2.0, weight_description=1.5)
    create_index(COLLECTION_NAME)

    query_by_text("two black men")

    retrieved = query_by_image_text2(
        img_path="/home/hanlingwang/PythonProject/SymbolEvolver/dataset/FHM/img/42953.png",
        text="its their character not their color that matters",
        elements=["human face", "text overlay", "contrast between two images"],
        description="This meme consists of two images of the same person, one showing his normal appearance and the other showing him with a shaved head...",
        weight_elements=2.0,
        weight_description=1.5
    )

    print(retrieved)
