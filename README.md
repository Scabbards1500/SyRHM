# MemOracle 🧠🔄

**MemOracle** is a multimodal meme analysis framework based on symbolic reasoning that automatically detects and analyzes harmful content, hate speech, and biased content in images through an automated pipeline processing system.

## ✨ Key Features

- 🔍 **Multi-stage Processing Pipeline**: Parser → Retrieval → Translator → Planner → Solver
- 🎯 **Multi-dataset Support**: FHM (Hate Speech), HarM (Harmful Content), MAMI (Misogyny), MultiOff (Offensive Content)
- 🤖 **Multimodal AI Integration**: Supports OpenAI, Qwen, and Claude vision-language models
- ⚡ **Symbolic Reasoning**: Converts natural language to symbolic logic expressions for reasoning
- 📊 **Retrieval-Augmented Generation**: CLIP embedding-based similar meme retrieval
- 🛠️ **Modular Design**: Each processing stage can run independently and be configured separately
- 🔧 **Flexible Model Support**: Both API-based and local model deployment options

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API Key, Qwen API Key, or Claude API Key
- Sufficient storage space for image datasets
- Optional: Local GPU for running local models

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd MemOracle

# Install dependencies
pip install -r requirements.txt
```

### Environment Configuration

1. Create a `.env` file and configure API keys:

```env
# OpenAI Configuration
OPENAI_VL_API_KEY=your_openai_vl_api_key
OPENAI_VL_MODEL=gpt-4-vision-preview
OPENAI_LLM_API_KEY=your_openai_llm_api_key
OPENAI_LLM_MODEL=gpt-4

# Qwen Configuration
QWEN_VL_API_KEY=your_qwen_vl_api_key
QWEN_VL_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_VL_MODEL=qwen-vl-plus
QWEN_LLM_API_KEY=your_qwen_llm_api_key
QWEN_LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_LLM_MODEL=qwen-plus

# Claude Configuration
CLAUDE_VL_API_KEY=your_claude_vl_api_key
CLAUDE_VL_MODEL=claude-3-opus-20240229
CLAUDE_LLM_API_KEY=your_claude_llm_api_key
CLAUDE_LLM_MODEL=claude-3-sonnet-20240229

# Local Models (Optional)
LOCAL_VLM_PATH=/path/to/your/local/vlm/model
LOCAL_LLM_PATH=/path/to/your/local/llm/model
LOCAL_MODEL_TYPE=transformers
LOCAL_CLIP_PATH=/path/to/your/clip/model
```

2. Prepare datasets:
   - Place datasets in the `dataset/` directory
   - Supported dataset formats: FHM, HarM, MAMI, MultiOff
   - Ensure image files are accessible

## 📝 Usage

### Basic Usage

```bash
# Run complete pipeline (default HarM dataset)
python main.py --dataset HarM

# Run specific dataset
python main.py --dataset FHM

# Run specific stages
python main.py --dataset HarM --stages parser translator

# Run only translation stage
python main.py --dataset FHM --stages translator

# Use API models
python main.py --dataset HarM --use_api_model --api_model qwen

# Use local models
python main.py --dataset HarM --use_local_model
```

### Stage Descriptions

1. **Parser** - Parse images and extract visual elements and text descriptions
2. **Retrieval** - Retrieve similar meme samples using CLIP embeddings
3. **Translator** - Convert natural language descriptions to symbolic logic expressions
4. **Planner** - Generate step-by-step reasoning plans
5. **Solver** - Generate final classification results based on reasoning plans

### Command Line Arguments

```bash
python main.py --help
```

- `--dataset`: Choose dataset (FHM, HarM, HarM-P, MultiOff)
- `--mode`: Choose mode (train, test)
- `--stages`: Specify stages to run (default: solver)
- `--use_api_model`: Use API-based models
- `--api_model`: Choose API model (openai, qwen, claude)
- `--use_local_model`: Use local models

## 📁 Project Structure

```
MemOracle/
├── config.py                 # Project configuration
├── main.py                   # Main pipeline controller
├── main_api.py              # API-based pipeline controller
├── .env                     # Environment variables
├── dataset/                 # Dataset directory
│   ├── FHM/                # FHM dataset
│   ├── HarM/               # HarM dataset
│   ├── MAMI/               # MAMI dataset
│   └── MultiOff/           # MultiOff dataset
├── pipeline/                # Core processing pipeline
│   ├── parser.py           # Image parsing module
│   ├── retrieval.py        # Retrieval module
│   ├── extractor.py        # Content extraction module
│   ├── translator.py       # Symbolic translation module
│   ├── planner.py          # Reasoning planning module
│   └── solver.py           # Solution generation module
├── prompts/                 # Prompt templates
│   ├── parser/             # Parser stage prompts
│   ├── planner/            # Planning stage prompts
│   ├── solver/             # Solver stage prompts
│   └── translator/         # Translation stage prompts
├── embedding/               # Embedding processing
│   ├── clip_embedding.py   # CLIP embedding implementation
│   └── clip_embedding_test.py
├── rag/                     # Retrieval-augmented generation
│   └── milvus_retrieval.py # Milvus vector retrieval
├── utils/                   # Utility functions
│   ├── modle_caller.py     # Model calling utilities
│   ├── clean_data.py       # Data cleaning utilities
│   └── csv_to_json.py      # Data format conversion
├── test/                    # Test files
│   ├── api_test.py         # API testing
│   └── milvus_test.py      # Milvus testing
└── output/                  # Output results directory
    ├── FHM/                # FHM processing results
    ├── HarM/               # HarM processing results
    └── MAMI/               # MAMI processing results
```

## ⚙️ Configuration

### Dataset Configuration

The project supports four types of content detection:

- **FHM**: Hate speech detection - Identifies attacks based on characteristics like race, religion, gender, etc.
- **MAMI**: Misogyny detection - Identifies discrimination, objectification, or violence against women
- **HarM**: Harmful content detection - Identifies multimodal content that may cause harm to individuals or society
- **MultiOff**: Offensive content detection - Identifies content likely to offend based on various personal characteristics

### API Configuration

The project supports three types of large language model APIs:

1. **OpenAI API**: Uses GPT-4 Vision for image understanding
2. **Qwen API**: Uses Qwen-VL series models for multimodal processing
3. **Claude API**: Uses Claude-3 series models for advanced reasoning

### Output Format

Output file formats for each stage:
- `*_parsered.json`: Image parsing results
- `*_retrieved_results.json`: Retrieval results
- `*_extracted_output.json`: Content extraction results
- `*_translator_output.json`: Symbolic translation results
- `*_planner_output.json`: Reasoning plans
- `*_solver_output.json`: Final solution results

## 🔧 Development Guide

### Adding New Datasets

1. Create a new dataset folder in the `dataset/` directory
2. Add new dataset configuration in the `DatasetConfig` class in `config.py`
3. Add dataset-specific prompts in the corresponding `prompts/` subdirectories

### Custom Processing Stages

Each processing stage is an independent class with a unified interface:

```python
class CustomStage:
    def run(self, dataset_config):
        # Implement custom processing logic
        pass
```

### Extending Retrieval Functionality

The project uses Milvus as a vector database, supporting:
- CLIP image embeddings
- Semantic similarity search
- Batch vector operations

## 📊 Performance Optimization

- Batch processing to reduce API call frequency
- Support for checkpoint resumption to avoid duplicate processing
- Configurable processing count limits (`limit_count`)
- Modular design supports parallel processing
- Local model support for offline processing

## 🧪 Testing

```bash
# Test API functionality
python test/api_test.py

# Test Milvus retrieval
python test/milvus_test.py

# Test CUDA availability
python test/cudatest.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI, Alibaba Cloud, and Anthropic for providing multimodal AI services
- CLIP model for image embeddings
- Milvus vector database
- Contributors of the related datasets

---

**Note**: This project is intended for academic research purposes only. Please ensure compliance with relevant API service terms of use and dataset license agreements.