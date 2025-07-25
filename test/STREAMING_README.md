# SymbolEvolver 逐条处理模式

## 概述

SymbolEvolver 现在支持两种处理模式：

1. **批量处理模式**（原有功能）：将整个数据集的JSON文件全部处理后再进行下一阶段
2. **逐条处理模式**（新功能）：每条数据经过完整的pipeline后立即保存

## 逐条处理模式的优势

- **内存效率**：不需要将整个数据集加载到内存中
- **断点续跑**：支持中断后继续处理，跳过已完成的数据
- **实时保存**：每条数据处理完成后立即保存，避免数据丢失
- **进度监控**：可以实时查看处理进度
- **错误隔离**：单条数据出错不会影响其他数据的处理

## 使用方法

### 命令行使用

```bash
# 逐条处理模式（默认）
python main.py --dataset FHM --mode streaming

# 批量处理模式
python main.py --dataset FHM --mode batch --stages parser translator planner solver
```

### 参数说明

- `--dataset`: 数据集名称，支持 FHM、HarM、MAMI
- `--mode`: 处理模式，streaming（逐条处理）或 batch（批量处理）
- `--stages`: 批量处理模式下要运行的阶段（逐条处理模式会运行所有阶段）

### 示例

```bash
# 逐条处理 FHM 数据集
python main.py --dataset FHM

# 逐条处理 MAMI 数据集
python main.py --dataset MAMI --mode streaming

# 批量处理 HarM 数据集，只运行解析阶段
python main.py --dataset HarM --mode batch --stages parser
```

## 数据格式

### 输入格式

逐条处理模式支持 JSONL 格式的输入文件，每行一个JSON对象：

```json
{"id": "001", "img": "image1.png", "text": "meme text"}
{"id": "002", "img": "image2.png", "text": "another meme"}
```

### 输出格式

输出为JSON数组格式，包含所有处理完成的数据：

```json
[
  {
    "id": "001",
    "img": "image1.png",
    "label": 1,
    "symbolic_description": {...},
    "symbolic_solution": [...],
    "retrieved": [],
    "symbolic_context": "..."
  },
  {
    "id": "002",
    "img": "image2.png",
    "label": 0,
    "symbolic_description": {...},
    "symbolic_solution": [...],
    "retrieved": [],
    "symbolic_context": "..."
  }
]
```

## 处理流程

逐条处理模式下，每条数据会依次经过以下阶段：

1. **Parser**: 解析图片，提取元素和描述
2. **Translator**: 翻译为符号逻辑表达式（跳过retrieval阶段）
3. **Planner**: 生成推理计划
4. **Solver**: 生成最终解决方案和标签

每个阶段处理完成后，数据会立即传递给下一个阶段，最终结果会保存到输出文件。

## 断点续跑

如果处理过程中中断，重新运行相同的命令会自动跳过已完成的数据：

```bash
# 第一次运行，处理前10条数据后中断
python main.py --dataset FHM

# 重新运行，会自动跳过前10条数据，从第11条开始处理
python main.py --dataset FHM
```

## 错误处理

- 单条数据处理失败不会影响其他数据
- 失败的数据会记录错误信息，但不会中断整个流程
- 所有错误都会在控制台输出，方便调试

## 测试

可以使用测试脚本验证功能：

```bash
python test_streaming.py
```

测试脚本会创建示例数据并运行逐条处理流程。

## 注意事项

1. 确保输入文件格式正确（JSONL格式）
2. 确保图片文件存在于指定目录
3. 确保API密钥配置正确
4. 逐条处理模式会跳过retrieval阶段，直接进行translation
5. 输出文件会实时更新，可以随时查看处理进度 