import json
import os
from pymilvus import MilvusClient, FieldSchema, CollectionSchema, DataType
import torch
from transformers import CLIPModel, CLIPImageProcessor, CLIPTokenizer
from PIL import Image
from embedding.clip_embedding import encode_text, encode_img, encode_image_text, build_enhanced_text

COLLECTION_NAME = "demo_collection"
DIMENSION = 512
# client = MilvusClient("milvus_demo.db")


def create_collection(client):
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)  # Ensure deletion of old schema collection

    fields = [
        FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=128, is_primary=True, auto_id=False),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=DIMENSION),
        FieldSchema(name="image_path", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=1024),
        FieldSchema(name="description", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="elements", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="label", dtype=DataType.VARCHAR, max_length=1024)  # Multi-label string
    ]

    schema = CollectionSchema(fields=fields, description="Image-text embedding collection")

    client.create_collection(
        collection_name=COLLECTION_NAME,
        schema=schema,
        consistency_level="Strong"
    )
    print("✅ Collection created.")


# Insert vector
def insert_vector(client, embedding, metadata):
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
    # For newer versions of pymilvus, high-level client insert may not return primary keys
    if isinstance(res, dict) and "primary_keys" in res:
        return res["primary_keys"][0]
    else:
        print(f"✅ Inserted vector with ID: {entity['id']}")
        return entity["id"]  # fallback: directly return the id used for insertion


# Search vector
def search_vector(client, query_vector, top_k=5):
    results = client.search(
        collection_name=COLLECTION_NAME,
        data=[query_vector],
        limit=top_k,
        output_fields=["id", "text", "image_path", "label", "description", "elements"]
    )
    return results[0]


def create_index(client, collection_name):
    index_params = client.prepare_index_params()
    index_params.add_index(
        index_name="IVF_FLAT",
        # Specify the field to create index on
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



def insert_from_json2( client, json_path=None, single_meme=None, img_base_path="./", weight_elements=1.0,
                      weight_description=1.0):
    """
    Insert meme data into Milvus.
    - If json_path is provided, batch insert.
    - If single_meme is provided, insert single record.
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

            # 👇 Fix label type when it's not a list
            img_label = item.get("label", [])
            if not isinstance(img_label, list):
                img_label = [img_label]

            enhanced_text = build_enhanced_text(item, weight_elements, weight_description)
            img_vec = encode_image_text(img_path, enhanced_text)

            insert_vector(
                client = client ,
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


# Text query
def query_by_text(client, text_query, top_k=5, ):
    vec = encode_text(text_query)[0]
    results = search_vector(client=client, query_vector=vec, top_k=top_k)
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


# Text and image query
def query_by_image_text(client, img_path, text_input, top_k=5):
    vec = encode_image_text(img_path, text_input)
    results = search_vector(client=client, query_vector=vec, top_k=top_k)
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


def query_by_image_text2(client, img_path, text, elements=None, description=None, top_k=5,
                         weight_elements=1.0, weight_description=1.0):
    # Concatenate temporary item dict to reuse build_enhanced_text
    dummy_item = {
        "text": text,
        "elements": elements or [],
        "description": description or ""
    }
    enhanced_text = build_enhanced_text(dummy_item, weight_elements, weight_description)
    vec = encode_image_text(img_path, enhanced_text)
    results = search_vector(client=client, query_vector=vec, top_k=top_k)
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

