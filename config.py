import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv(override=True)


class Config:
    # OpenAI VL
    OPENAI_VL_API_KEY = os.getenv("OPENAI_VL_API_KEY")
    OPENAI_VL_MODEL = os.getenv("OPENAI_VL_MODEL")

    # OpenAI LLM
    OPENAI_LLM_API_KEY = os.getenv("OPENAI_LLM_API_KEY")
    OPENAI_LLM_MODEL = os.getenv("OPENAI_LLM_MODEL")

    # QWEN VL
    QWEN_VL_API_KEY = os.getenv("QWEN_VL_API_KEY")
    QWEN_VL_BASE_URL = os.getenv("QWEN_VL_BASE_URL")
    QWEN_VL_MODEL = os.getenv("QWEN_VL_MODEL")

    # QWEN LLM
    QWEN_LLM_API_KEY = os.getenv("QWEN_LLM_API_KEY")
    QWEN_LLM_BASE_URL = os.getenv("QWEN_LLM_BASE_URL")
    QWEN_LLM_MODEL = os.getenv("QWEN_LLM_MODEL")

    # Local Models
    LOCAL_VLM_PATH = os.getenv("LOCAL_VLM_PATH")
    LOCAL_LLM_PATH = os.getenv("LOCAL_LLM_PATH")
    LOCAL_MODEL_TYPE = os.getenv("LOCAL_MODEL_TYPE", "transformers")  # 支持 ollama, vllm, transformers 等

    # Local Clip
    LOCAL_CLIP_PATH = os.getenv("LOCAL_CLIP_PATH")

    CLAUDE_VL_API_KEY = os.getenv("CLAUDE_VL_API_KEY")
    CLAUDE_VL_MODEL = os.getenv("CLAUDE_VL_MODEL")
class DatasetConfig:
    """数据集配置类，统一管理不同数据集的路径和参数"""

    def __init__(self, dataset_name: str, mode: str):
        self.dataset_name = dataset_name
        self.mode = mode
        self._init_paths()
        self._init_contexts()

    def _init_paths(self):
        """初始化数据集相关的路径"""
        base_dataset_dir = "dataset"
        base_output_dir = "output"
        # self.input_path = f"./{base_dataset_dir}/{self.dataset_name}/{self.mode}.jsonl"
        # self.image_dir = f"./{base_dataset_dir}/{self.dataset_name}/img"
        self.input_path = f"/root/autodl-tmp/dataset/dataset_100/{self.dataset_name}/{self.mode}.jsonl"
        self.image_dir = f"/root/autodl-tmp/dataset/dataset_100/{self.dataset_name}/img"
        # 定义各阶段的输出路径
        self.parsed_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_parsered.json"
        self.retrieved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_retrieved_results.json"
        self.extracted_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_extracted_output.json"
        self.translated_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_translator_output.json"
        # self.planned_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_planner_output.json"
        self.planned_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_planner_output.json"
        self.solved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_solver_output.json"

        # self.solved_output = f"{base_output_dir}/{self.dataset_name}/{self.dataset_name}_solver_output.json"
    def _init_contexts(self):
        """初始化数据集的上下文定义"""
        if self.dataset_name == "FHM":
            self.context_definition = """
                Multi-modal unit consisting of an image and an embedded text that has the potential 
                to cause harm.
            """
            # self.context_definition = """
            #     A meme is considered harmful if it contains a direct or indirect attack on people based on characteristics,
            #     including ethnicity, race, nationality, immigration status, religion, caste, sex, gender identity, sexual orientation,
            #      and disability or disease. We define attack as violent or dehumanizing
            #      (comparing people to non-human things, e.g. animals) speech, statements of inferiority,
            #      and calls for exclusion or segregation. Mocking hate crime is also considered hate speech.
            # """
        elif self.dataset_name == "MAMI":
            self.context_definition = """
                meme is misogynous if it conceptually describes an offensive, sexist, or hateful scene 
                (weak or strong, implicitly or cexplicitly) having as target a woman or a group of women. 
                Misogyny can be expressed in the form of shaming, stereotype, objectification, and/or violence.
            """
        elif self.dataset_name == "HarM" or self.dataset_name == "HarM-P":
            self.context_definition = """
                Multi-modal unit consisting of an image and an embedded text that has the potential 
                to cause harm to an individual, an organization, a community, or society
            """
        elif self.dataset_name == "MultiOff":
            self.context_definition = """
                        A meme is considered offensive if it contains content that is likely to offend, insult, 
                        or upset people based on factors such as race, ethnicity, religion, gender, sexual orientation, 
                        political views, or other personal characteristics. Offensive content may include offensive speech, 
                        discriminatory language, vulgarity, or content that mocks or belittles specific groups or individuals.
                    """

