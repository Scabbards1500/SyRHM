import json
import os
import shutil

# 配置路径
json_path = "D:\python\SymbolEvolver\dataset\FHM\parsered_train.json"           # 你的 JSON 文件路径
img_dir = r"C:\Users\scaaa\Downloads\Compressed\archive_4\data\img"                   # 原始图片文件夹
output_dir = r"C:\Users\scaaa\Downloads\Compressed\archive_4\data\img2"               # 目标图片文件夹

# 创建输出文件夹（如果不存在）
os.makedirs(output_dir, exist_ok=True)

# 读取 JSON 内容（支持多条数据在一个文件中）
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# 遍历每条数据
for item in data:
    img_path = item.get("img")
    if not img_path:
        continue

    # 提取 ID 并格式化为 5 位（前补零）
    img_id = int(item["id"])
    padded_id = f"{img_id:05d}"
    filename = f"{padded_id}.png"

    src_path = os.path.join(img_dir, filename)
    dst_path = os.path.join(output_dir, filename)

    # 复制文件
    if os.path.exists(src_path):
        shutil.copy(src_path, dst_path)
        print(f"Copied: {filename}")
    else:
        print(f"Missing: {src_path}")
