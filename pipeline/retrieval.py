import json
import os
from pymilvus import MilvusClient
from rag.milvus_retrieval import (
    query_by_image_text2,
    create_collection,
    insert_from_json2,
    create_index,
    COLLECTION_NAME
)
from config import Config


class RetrievalStage:
    """检索阶段：基于 Milvus 向量数据库进行相似性检索"""

    def __init__(self):
        self.client = MilvusClient("milvus_demo.db")
        self.top_k = 5  # 检索的相似项目数量
        self.weight_elements = 2.0  # 元素权重
        self.weight_description = 1.5  # 描述权重

    def _prepare_collection(self, dataset_config):
        """准备 Milvus 集合，如果不存在则创建并插入数据"""
        print("Preparing Milvus collection...")

        # 检查集合是否存在，如果不存在则创建
        if not self.client.has_collection(COLLECTION_NAME):
            print("Creating new Milvus collection...")
            create_collection()

            # 插入训练数据用于检索
            print("Inserting training data into Milvus...")
            train_data_path = dataset_config.parsed_output.replace("_parsered.json", "_train_data.json")

            # 如果没有专门的训练数据文件，使用解析的数据作为检索库
            if not os.path.exists(train_data_path):
                print(f"Using parsed data as retrieval database: {dataset_config.parsed_output}")
                train_data_path = dataset_config.parsed_output

            # 插入数据到 Milvus
            insert_from_json2(
                json_path=train_data_path,
                img_base_path=f"dataset/{dataset_config.dataset_name}/",
                weight_elements=self.weight_elements,
                weight_description=self.weight_description
            )

            # 创建索引
            print("Creating index...")
            create_index(COLLECTION_NAME)
            print("Milvus collection preparation completed")
        else:
            print("Milvus collection already exists")

    def _retrieve_similar_items(self, item, dataset_config):
        """为单个项目检索相似项目"""
        if dataset_config.dataset_name == "HarM":
            img_filename = os.path.basename(item["image"])
        else:
            img_filename = os.path.basename(item["img"])

        img_path = os.path.join(f"{dataset_config.image_dir}", img_filename)

        # 构建检索参数
        text = item.get("text", "")

        elements = item.get("elements", [])
        description = item.get("description", "")

        # 如果 elements 是字符串，转换为列表
        if isinstance(elements, str):
            elements = [elem.strip() for elem in elements.split(",")]

        try:
            # 使用图像+文本进行检索
            retrieved_items = query_by_image_text2(
                img_path=img_path,
                text=text,
                elements=elements,
                description=description,
                top_k=self.top_k,
                weight_elements=self.weight_elements,
                weight_description=self.weight_description
            )

            return retrieved_items

        except Exception as e:
            print(f"Error retrieving item {item['id']}: {e}")
            return []

    def run(self, dataset_config):
        """执行检索阶段"""
        print("--- Running Retrieval Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.parsed_output}")
        print(f"Output: {dataset_config.retrieved_output}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.retrieved_output), exist_ok=True)

        # 准备 Milvus 集合
        self._prepare_collection(dataset_config)

        # 读取解析的数据
        try:
            with open(dataset_config.parsed_output, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"Input file not found: {dataset_config.parsed_output}")
            return
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON file: {e}")
            return

        print(f"Processing {len(data)} items...")

        # 为每个项目进行检索
        output = []
        for idx, item in enumerate(data):
            print(f"\nProcessing {idx + 1}/{len(data)} (ID: {item['id']})")

            # 检索相似项目
            similar_items = self._retrieve_similar_items(item, dataset_config)

            # 构建结果项
            output_item = {
                "id": item["id"],
                "img": item["img"],
                "text": item["text"],
                "elements": item.get("elements", []),
                "description": item.get("description", ""),
                "retrieved": similar_items
            }

            output.append(output_item)

            # 显示检索结果摘要
            print(f"Retrieved {len(similar_items)} similar items")
            if similar_items:
                best_match = similar_items[0]
                print(f"Best match: ID={best_match['id']}, Score={best_match['score']}")

            # 实时保存结果
            try:
                with open(dataset_config.retrieved_output, 'w', encoding='utf-8') as f:
                    json.dump(output, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"Error saving results: {e}")

        print(f"Retrieval stage completed. Results saved to: {dataset_config.retrieved_output}")

        # 显示统计信息
        total_retrieved = sum(len(item["retrieved"]) for item in output)
        avg_retrieved = total_retrieved / len(output) if output else 0
        print(f"Statistics: Total {total_retrieved} items retrieved, average {avg_retrieved:.1f} per item")

        print("--- Retrieval Stage Finished ---\n")


if __name__ == "__main__":
    from config import DatasetConfig

    dataset = "FHM"
    config = DatasetConfig(dataset)
    retrieval = RetrievalStage()
    retrieval.run(config)
