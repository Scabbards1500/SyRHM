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


class InsertionStage:
    """数据插入阶段：将解析后的数据插入到 Milvus 向量数据库"""

    def __init__(self):
        self.client = MilvusClient("milvus_demo.db")
        self.weight_elements = 2.0
        self.weight_description = 1.5

    def meme_exists(self, meme_id):
        """判断 meme 是否已存在于 Milvus"""
        print("meme_id", meme_id)
        try:
            result = self.client.query(
                collection_name=COLLECTION_NAME,
                filter=f'id == {int(meme_id)}',  # <-- 修正：去掉双引号
                output_fields=["id"]
            )
            return len(result) > 0
        except Exception as e:
            print(f"Error querying meme ID {meme_id}: {e}")
            return False

    def run(self, dataset_config):
        print("--- Running Insertion Stage ---")
        print(f"Dataset: {dataset_config.dataset_name} (for insertion)")
        print(f"Data source: {dataset_config.parsed_output}")

        if not self.client.has_collection(COLLECTION_NAME):
            print("Creating new Milvus collection...")
            create_collection()
            print("Creating index...")
            create_index(COLLECTION_NAME)

        if not os.path.exists(dataset_config.parsed_output):
            print(f"Error: Parsed data file not found at {dataset_config.parsed_output}")
            return

        with open(dataset_config.parsed_output, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"Total memes to process: {len(data)}")

        for idx, meme in enumerate(data):
            meme_id = meme.get("id")
            if not meme_id:
                print(f"Skipping meme with no ID: index {idx}")
                continue

            if self.meme_exists(meme_id):
                print(f"[{idx + 1}] Meme ID '{meme_id}' already exists. Skipping.")
                continue

            try:
                print(f"[{idx + 1}] Inserting new meme ID: {meme_id}")
                insert_from_json2(
                    json_path=None,  # 改为直接插入一条数据
                    single_meme=meme,  # 你需要在 insert_from_json2 中支持这个参数
                    img_base_path=f"dataset/{dataset_config.dataset_name}/",
                    weight_elements=self.weight_elements,
                    weight_description=self.weight_description
                )
            except Exception as e:
                print(f"Error inserting meme ID {meme_id}: {e}")

        print("--- Insertion Stage Finished ---\n")



class RetrievalStage:
    """检索阶段：基于 Milvus 向量数据库进行相似性检索"""

    def __init__(self):
        self.client = MilvusClient("milvus_demo.db")
        self.top_k = 5  # 检索的相似项目数量
        self.weight_elements = 2.0  # 元素权重
        self.weight_description = 1.5  # 描述权重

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
            print(f"Error retrieving item {item.get('id', 'N/A')}: {e}")
            return []

    def run(self, dataset_config):
        try:
            stats = self.client.get_collection_stats(COLLECTION_NAME)
            total_entities = stats.get("row_count", 0)
            print(f"📊 Total entries in collection '{COLLECTION_NAME}': {total_entities}")
        except Exception as e:
            print(f"⚠️ Failed to retrieve collection stats: {e}")
        """
        执行检索阶段。
        这个阶段应该使用测试数据的配置来运行。
        """
        print("--- Running Retrieval Stage ---")
        print(f"Dataset: {dataset_config.dataset_name} (for retrieval)")
        print(f"Input: {dataset_config.parsed_output}")
        print(f"Output: {dataset_config.retrieved_output}")

        # 确保输出目录存在
        os.makedirs(os.path.dirname(dataset_config.retrieved_output), exist_ok=True)

        # 检查 Milvus 集合是否存在
        if not self.client.has_collection(COLLECTION_NAME):
            print(f"Error: Milvus collection '{COLLECTION_NAME}' not found.")
            print("Please run the Insertion Stage first to create and populate the collection.")
            return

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

        print(f"Processing {len(data)} items for retrieval...")

        # 为每个项目进行检索
        output = []
        for idx, item in enumerate(data):
            print(f"\nProcessing {idx + 1}/{len(data)} (ID: {item.get('id', 'N/A')})")

            # 检索相似项目
            similar_items = self._retrieve_similar_items(item, dataset_config)

            # 构建结果项
            output_item = {
                "id": item.get("id"),
                "img": item.get("img"),
                "text": item.get("text"),
                "elements": item.get("elements", []),
                "description": item.get("description", ""),
                "retrieved": similar_items
            }
            output.append(output_item)

            # 显示检索结果摘要
            print(f"Retrieved {len(similar_items)} similar items")
            if similar_items:
                best_match = similar_items[0]
                print(f"Best match: ID={best_match.get('id', 'N/A')}, Score={best_match.get('score', 'N/A')}")

            # 实时保存结果，避免程序中断时丢失所有进度
            try:
                with open(dataset_config.retrieved_output, 'w', encoding='utf-8') as f:
                    json.dump(output, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"Error saving results: {e}")

        print(f"\nRetrieval stage completed. Results saved to: {dataset_config.retrieved_output}")

        # 显示统计信息
        total_retrieved = sum(len(item["retrieved"]) for item in output)
        avg_retrieved = total_retrieved / len(output) if output else 0
        print(f"Statistics: Total {total_retrieved} items retrieved, average {avg_retrieved:.1f} per item.")

        print("--- Retrieval Stage Finished ---\n")


if __name__ == "__main__":
    from config import DatasetConfig

    # 这是一个如何使用新类的示例
    # 在实际的主流程中，您会分别配置和调用这两个阶段

    # 1. 假设我们为 "FHM" 数据集运行插入阶段（使用训练数据）
    # 注意: 在实际使用中, 您需要确保 'parsed_output' 指向解析后的 *训练* 数据
    print("--- Example: Running Insertion for FHM Training Data ---")
    fhm_train_config = DatasetConfig("FHM")
    # 假设解析后的训练数据在 fhm_train_config.parsed_output
    insertion = InsertionStage()
    insertion.run(fhm_train_config)

    # 2. 然后，为 "FHM" 数据集运行检索阶段（使用测试数据）
    # 注意: 在实际使用中, 您需要确保 'parsed_output' 指向解析后的 *测试* 数据
    print("--- Example: Running Retrieval for FHM Test Data ---")
    fhm_test_config = DatasetConfig("FHM")
    # 假设解析后的测试数据也在 fhm_test_config.parsed_output
    # 并且 fhm_test_config.retrieved_output 是您想保存检索结果的地方
    retrieval = RetrievalStage()
    retrieval.run(fhm_test_config)
