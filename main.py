import json
import os
from pymilvus import MilvusClient, FieldSchema, CollectionSchema, DataType
import torch
from transformers import CLIPModel, CLIPImageProcessor, CLIPTokenizer
from PIL import Image
from embedding.clip_embedding import encode_text,encode_img,encode_image_text,build_enhanced_text
from rag.milvus_retrieval import create_collection, insert_from_json2, create_index, query_by_text,query_by_image_text2


# 先把train dataset 的数据通过vllm转化成一个长长的json，这个直接通过代码解决，得到这个json中间文件
train_json_path = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/parsered_train_FHM.json"
test_json_path = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/train.json"
image_folder = "/home/hanlingwang/PythonProject/SymbolEvolver/dataset"


# json文件里面的内容全部存入milvus向量数据库（带标签）
COLLECTION_NAME = "demo_collection"
client = MilvusClient("milvus_demo.db")
DIMENSION = 512

create_collection()
insert_from_json2(train_json_path, img_base_path=image_folder, weight_elements=2.0, weight_description=1.5)
create_index(COLLECTION_NAME)



# 输入test dataset的数据
with open(test_json_path, 'r') as f:
    test_data = json.load(f)

# 从向量数据库中通过test data 召回相关的train data，并且和context info 以及symbo cot prompt 一起放入llm traslator
all_results = []

for item in test_data:
    img = item['img']
    text = item['text']
    id_ = item['id']
    img_path = os.path.join(image_folder, img)

    # 🔁 如果有元素和描述可以补充，放到这里（或者用默认值）
    elements = ["default element"]  # 或者你从某处加载
    description = "default description"

    print(f"🔍 Retrieving for ID {id_} - {text}")

    result = query_by_image_text2(
        img_path=img_path,
        text=text,
        elements=elements,
        description=description,
        weight_elements=2.0,
        weight_description=1.5
    )

    all_results.append({
        "id": id_,
        "img":img,
        "text": text,
        "retrieved": result
    })

# === 可选：将召回结果保存为 JSON ===
with open("dataset/retrieved_results.json", "w", encoding='utf-8') as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)





# 得到一整个内容后， explainer根据整个相关联的内容的好坏判断





