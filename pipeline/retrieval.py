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
    """Data insertion stage: Insert parsed data into Milvus vector database"""

    def __init__(self):
        self.weight_elements = 2.0
        self.weight_description = 1.5
        self.client = None



    def meme_exists(self, meme_id):
        """Check if meme already exists in Milvus"""
        print("meme_id", meme_id)
        try:
            # Note: Strings need to be quoted
            result = self.client.query(
                collection_name=COLLECTION_NAME,
                filter=f'id == "{meme_id}"',
                output_fields=["id"]
            )
            return len(result) > 0
        except Exception as e:
            print(f"Error querying meme ID {meme_id}: {e}")
            return False

    def run(self, dataset_config):
        print("--- Running Insertion Stage ---")
        self.client = MilvusClient("milvus_demo.db")
        print(f"Dataset: {dataset_config.dataset_name} (for insertion)")
        print(f"Data source: {dataset_config.parsed_output}")

        if not self.client.has_collection(COLLECTION_NAME):
            print("Creating new Milvus collection...")
            create_collection(self.client)
            print("Creating index...")
            create_index(client=self.client,collection_name=COLLECTION_NAME)

        if not os.path.exists(dataset_config.parsed_output):
            print(f"Error: Parsed data file not found at {dataset_config.parsed_output}")
            return

        with open(dataset_config.parsed_output, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"Total memes to process: {len(data)}")

        for idx, meme in enumerate(data):
            meme_id = str(meme.get("id"))
            if not meme_id:
                print(f"Skipping meme with no ID: index {idx}")
                continue

            if self.meme_exists(meme_id):
                print(f"[{idx + 1}] Meme ID '{meme_id}' already exists. Skipping.")
                continue

            try:
                print(f"[{idx + 1}] Inserting new meme ID: {meme_id}")
                insert_from_json2(
                    client= self.client,
                    json_path=None,  # Changed to directly insert one piece of data
                    single_meme=meme,  # You need to support this parameter in insert_from_json2
                    # img_base_path=f"dataset/{dataset_config.dataset_name}/img",
                    img_base_path=dataset_config.image_dir,
                    weight_elements=self.weight_elements,
                    weight_description=self.weight_description
                )
            except Exception as e:
                print(f"Error inserting meme ID {meme_id}: {e}")

        print("--- Insertion Stage Finished ---\n")



class RetrievalStage:
    """Retrieval stage: Perform similarity search based on Milvus vector database"""

    def __init__(self):
        self.top_k = 6  # Number of similar items to retrieve
        self.weight_elements = 2.0  # Element weight
        self.weight_description = 1.5  # Description weight
        self.client = None

    def _retrieve_similar_items(self, item, dataset_config):
        """Retrieve similar items for a single item"""
        img_filename = os.path.basename(item["img"])
        print("img_filename",img_filename)

        img_path = os.path.join(f"{dataset_config.image_dir}", img_filename)
        print("img_path",dataset_config.image_dir)

        # Build retrieval parameters
        text = item.get("text", "")
        elements = item.get("elements", [])
        description = item.get("description", "")

        # If elements is a string, convert to list
        if isinstance(elements, str):
            elements = [elem.strip() for elem in elements.split(",")]

        try:
            # Use image + text for retrieval
            retrieved_items = query_by_image_text2(
                client=self.client,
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
        self.client = MilvusClient("milvus_demo.db")
        try:
            stats = self.client.get_collection_stats(COLLECTION_NAME)
            total_entities = stats.get("row_count", 0)
            print(f"📊 Total entries in collection '{COLLECTION_NAME}': {total_entities}")
        except Exception as e:
            print(f"⚠️ Failed to retrieve collection stats: {e}")
        """
        Execute retrieval stage.
        This stage should be run using test data configuration.
        """
        print("--- Running Retrieval Stage ---")
        print(f"Dataset: {dataset_config.dataset_name} (for retrieval)")
        print(f"Input: {dataset_config.parsed_output}")
        print(f"Output: {dataset_config.retrieved_output}")

        # Ensure output directory exists
        os.makedirs(os.path.dirname(dataset_config.retrieved_output), exist_ok=True)

        # Check if Milvus collection exists
        if not self.client.has_collection(COLLECTION_NAME):
            print(f"Error: Milvus collection '{COLLECTION_NAME}' not found.")
            print("Please run the Insertion Stage first to create and populate the collection.")
            return

        # Read parsed data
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

        # Perform retrieval for each item
        output = []
        for idx, item in enumerate(data):
            print(f"\nProcessing {idx + 1}/{len(data)} (ID: {item.get('id', 'N/A')})")

            # Retrieve similar items
            similar_items = self._retrieve_similar_items(item, dataset_config)

            # Build result item
            output_item = {
                "id": item.get("id"),
                "img": item.get("img"),
                "text": item.get("text"),
                "elements": item.get("elements", []),
                "description": item.get("description", ""),
                "retrieved": similar_items
            }
            output.append(output_item)

            # Display retrieval result summary
            print(f"Retrieved {len(similar_items)} similar items")
            if similar_items:
                best_match = similar_items[0]
                print(f"Best match: ID={best_match.get('id', 'N/A')}, Score={best_match.get('score', 'N/A')}")

            # Real-time save results to avoid losing all progress when program is interrupted
            try:
                with open(dataset_config.retrieved_output, 'w', encoding='utf-8') as f:
                    json.dump(output, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"Error saving results: {e}")

        print(f"\nRetrieval stage completed. Results saved to: {dataset_config.retrieved_output}")

        # Display statistics
        total_retrieved = sum(len(item["retrieved"]) for item in output)
        avg_retrieved = total_retrieved / len(output) if output else 0
        print(f"Statistics: Total {total_retrieved} items retrieved, average {avg_retrieved:.1f} per item.")

        print("--- Retrieval Stage Finished ---\n")
