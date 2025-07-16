# SymbolEvolver 🧠🔄

**SymbolEvolver** 是一个基于符号推理的多模态 meme 分析框架，通过自动化的流水线处理来检测和分析图像中的有害内容、仇恨言论和偏见内容。

## ✨ 主要特性

- 🔍 **多阶段处理流水线**：Parser → Retrieval → Translator → Planner → Solver
- 🎯 **多数据集支持**：FHM（仇恨言论）、HarM（有害内容）、MAMI（厌女症）
- 🤖 **多模态AI集成**：支持 OpenAI 和通义千问的视觉语言模型
- ⚡ **符号推理**：将自然语言转换为符号逻辑表达式进行推理
- 📊 **检索增强生成**：基于 CLIP 嵌入的相似 meme 检索
- 🛠️ **模块化设计**：每个处理阶段都可独立运行和配置

## 🚀 快速开始

### 环境要求

- Python 3.8+
- OpenAI API Key 或 通义千问 API Key
- 足够的存储空间用于图像数据集

### 安装依赖

```bash
# 克隆仓库
git clone <repository-url>
cd SymbolEvolver

# 安装依赖包
pip install -r requirements.txt
```

### 环境配置

1. 创建 `.env` 文件并配置 API 密钥：

```env
# OpenAI 配置
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4-vision-preview

# 通义千问配置
QWEN_API_KEY=your_qwen_api_key
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen-vl-plus
```

2. 准备数据集：
   - 将数据集放置在 `dataset/` 目录下
   - 支持的数据集格式：FHM、HarM、MAMI
   - 确保图像文件可访问

## 📝 使用方法

### 基本用法

```bash
# 运行完整流水线（默认 FHM 数据集）
python main.py --dataset FHM

# 运行指定数据集
python main.py --dataset MAMI

# 运行特定阶段
python main.py --dataset HarM --stages parser translator

# 只运行翻译阶段
python main.py --dataset FHM --stages translator
```

### 阶段说明

1. **Parser** - 解析图像，提取视觉元素和文本描述
2. **Retrieval** - 检索相似的 meme 样本
3. **Translator** - 将自然语言描述转换为符号逻辑表达式
4. **Planner** - 生成逐步推理计划
5. **Solver** - 基于推理计划生成最终分类结果

### 命令行参数

```bash
python main.py --help
```

- `--dataset`: 选择数据集 (FHM, HarM, MAMI)
- `--stages`: 指定要运行的阶段 (默认: translator)

## 📁 项目结构

```
SymbolEvolver/
├── config.py                 # 项目配置文件
├── main.py                   # 主控脚本
├── find_imgs.py              # 图像文件管理工具
├── .env                      # 环境变量配置
├── dataset/                  # 数据集目录
│   ├── FHM/                 # FHM 数据集
│   ├── HarM/                # HarM 数据集
│   └── MAMI/                # MAMI 数据集
├── pipeline/                 # 核心处理流水线
│   ├── parser.py            # 图像解析模块
│   ├── retrieval.py         # 检索模块
│   ├── translator.py        # 符号翻译模块
│   ├── planner.py           # 推理规划模块
│   └── solver.py            # 求解模块
├── prompts/                  # 提示词模板
│   ├── planner/             # 规划阶段提示词
│   ├── solver/              # 求解阶段提示词
│   └── translator_prompt.py # 翻译阶段提示词
├── embedding/                # 嵌入向量处理
│   ├── clip_embedding.py    # CLIP 嵌入实现
│   └── clip_embedding_test.py
├── rag/                      # 检索增强生成
│   ├── milvus_retrieval.py  # Milvus 向量检索
│   ├── milvus_service_start.py
│   └── milvus_test.py
├── utils/                    # 工具函数
│   └── csv_to_json.py       # 数据格式转换
└── output/                   # 输出结果目录
    ├── FHM/                 # FHM 处理结果
    ├── HarM/                # HarM 处理结果
    └── MAMI/                # MAMI 处理结果
```

## ⚙️ 配置说明

### 数据集配置

项目支持三种类型的内容检测：

- **FHM**: 仇恨言论检测 - 识别基于种族、宗教、性别等特征的攻击性内容
- **MAMI**: 厌女症检测 - 识别对女性的歧视、物化或暴力内容  
- **HarM**: 有害内容检测 - 识别可能对个人或社会造成伤害的多模态内容

### API 配置

项目支持两种大语言模型 API：

1. **OpenAI API**: 使用 GPT-4 Vision 进行图像理解
2. **通义千问 API**: 使用 Qwen-VL 系列模型进行多模态处理

### 输出格式

每个阶段的输出文件格式：
- `*_parsered.json`: 图像解析结果
- `*_retrieved_results.json`: 检索结果
- `*_translator_output.json`: 符号翻译结果
- `*_planner_output.json`: 推理计划
- `*_solver_output.json`: 最终求解结果

## 🔧 开发指南

### 添加新数据集

1. 在 `dataset/` 目录下创建新的数据集文件夹
2. 在 `config.py` 中的 `DatasetConfig` 类中添加新数据集的配置
3. 在相应的 `prompts/` 子目录中添加数据集特定的提示词

### 自定义处理阶段

每个处理阶段都是独立的类，继承统一的接口：

```python
class CustomStage:
    def run(self, dataset_config):
        # 实现自定义处理逻辑
        pass
```

### 扩展检索功能

项目使用 Milvus 作为向量数据库，支持：
- CLIP 图像嵌入
- 语义相似度搜索
- 批量向量操作

## 📊 性能优化

- 使用批处理减少 API 调用次数
- 支持断点续传，避免重复处理
- 可配置处理数量限制（`limit_count`）
- 模块化设计支持并行处理



## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- OpenAI 和 Alibaba Cloud 提供的多模态 AI 服务
- CLIP 模型用于图像嵌入
- Milvus 向量数据库
- 相关数据集的贡献者们

---

**注意**: 本项目仅用于学术研究目的，请确保遵循相关 API 服务的使用条款和数据集的许可协议。 