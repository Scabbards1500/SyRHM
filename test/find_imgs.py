import json
import os
import shutil

# 配置路径
dataset = "MAMI"
if dataset == "FHM":
    json_path = r"D:\PythonProject\SymbolEvolver\dataset\FHM\FHM_parsered.json"           # 你的 JSON 文件路径
    img_dir = r"C:\Users\87341\Desktop\llm\archive\data\img"                   # 原始图片文件夹
    output_dir = r"D:\PythonProject\SymbolEvolver\utils\find_img\FHM"               # 目标图片文件夹
elif dataset == "HarM":
    json_path = r"D:\PythonProject\SymbolEvolver\dataset\HarM\HarM_parsered.json"  # 你的 JSON 文件路径
    img_dir = r"C:\Users\87341\Desktop\llm\mmf-master\mmf-master\data\datasets\memes\defaults\images" # 原始图片文件夹
    output_dir = r"D:\PythonProject\SymbolEvolver\utils\find_img\HarM"
elif dataset == "MAMI":
    json_path = r"D:\PythonProject\SymbolEvolver\dataset\MAMI\MAMI_parsered.json"  # 你的 JSON 文件路径
    img_dir = r"C:\Users\87341\Desktop\llm\MAMI DATASET-20250623T080815Z-1-001\MAMI DATASET\training\TRAINING"  # 原始图片文件夹
    output_dir = r"D:\PythonProject\SymbolEvolver\utils\find_img\MAMI"
# 创建输出文件夹（如果不存在）
os.makedirs(output_dir, exist_ok=True)

# 读取 JSON 内容（支持多条数据在一个文件中）
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# 遍历每条数据
for item in data:
    # 提取 ID 并格式化为 5 位（前补零）
    img_id = item["img"]
    filename = img_id

    src_path = os.path.join(img_dir, filename)
    dst_path = os.path.join(output_dir, filename)

    # 复制文件
    if os.path.exists(src_path):
        shutil.copy(src_path, dst_path)
        print(f"Copied: {filename}")
    else:
        print(f"Missing: {src_path}")
