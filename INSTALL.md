# SymbolEvolver 安装指南

## 环境要求

- Python 3.8 或更高版本
- 至少 8GB RAM（推荐 16GB+）
- 支持 CUDA 的 GPU（可选，用于加速 CLIP 模型）

## 快速安装

### 1. 克隆项目
```bash
git clone <repository-url>
cd SymbolEvolver_final
```

### 2. 创建虚拟环境（推荐）
```bash
# 使用 conda
conda create -n symbolevolver python=3.9
conda activate symbolevolver

# 或使用 venv
python -m venv symbolevolver
source symbolevolver/bin/activate  # Linux/Mac
# symbolevolver\Scripts\activate  # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置环境变量
创建 `.env` 文件并配置以下变量：
```env
# OpenAI API 配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4

# Qwen API 配置（用于图像解析）
QWEN_API_KEY=your_qwen_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/api/v1
QWEN_MODEL=qwen-vl-plus
```

## 详细安装说明

### 核心依赖说明

1. **openai**: OpenAI API 客户端，用于 GPT 模型调用
2. **python-dotenv**: 环境变量管理
3. **requests**: HTTP 请求库，用于 API 调用
4. **Pillow**: 图像处理库
5. **torch**: PyTorch 深度学习框架
6. **transformers**: Hugging Face transformers，用于 CLIP 模型
7. **pymilvus**: Milvus 向量数据库客户端
8. **numpy**: 数值计算库
9. **pandas**: 数据处理库

### GPU 支持（可选）

如果您有 NVIDIA GPU 并想使用 CUDA 加速：

```bash
# 安装 CUDA 版本的 PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 可选依赖

取消注释 `requirements.txt` 中的可选依赖来安装：

```bash
# 开发工具
pip install jupyter matplotlib seaborn

# 测试工具
pip install pytest pytest-cov

# 代码质量工具
pip install black flake8 isort

# 性能监控
pip install psutil memory-profiler
```

## 验证安装

运行以下命令验证安装是否成功：

```bash
# 检查 Python 版本
python --version

# 检查关键依赖
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import pymilvus; print(f'PyMilvus: {pymilvus.__version__}')"

# 测试项目导入
python -c "from pipeline import ParserStage, TranslatorStage, PlannerStage, SolverStage; print('✅ 项目导入成功')"
```

## 常见问题

### 1. PyTorch 安装失败
```bash
# 尝试从官方源安装
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### 2. Milvus 连接问题
确保 Milvus 服务正在运行：
```bash
# 启动 Milvus 服务（如果使用 Docker）
docker-compose up -d
```

### 3. CUDA 版本不匹配
检查 CUDA 版本并安装对应版本的 PyTorch：
```bash
nvidia-smi  # 查看 CUDA 版本
```

### 4. 内存不足
如果遇到内存不足问题：
- 减少批处理大小
- 使用 CPU 模式运行
- 增加系统内存

## 下一步

安装完成后，请参考 `README.md` 了解如何使用 SymbolEvolver 项目。 