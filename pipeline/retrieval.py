class RetrievalStage:
    def __init__(self):
        pass

    def run(self, dataset_config):
        print("--- Retrieval Stage ---")
        print(f"Dataset: {dataset_config.dataset_name}")
        print(f"Input: {dataset_config.parsed_output}")
        print(f"Output: {dataset_config.retrieved_output}")
        pass