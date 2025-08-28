import os
import json
import shutil
from pathlib import Path


def create_dataset_100():
    """创建包含前100个样本的数据集"""

    # 创建主目录
    main_dir = "dataset_100"
    if os.path.exists(main_dir):
        shutil.rmtree(main_dir)
    os.makedirs(main_dir)

    # 数据集列表
    datasets = ["FHM", "MAMI", "HarM"]

    for dataset in datasets:
        print(f"处理数据集: {dataset}")

        # 创建数据集目录
        dataset_dir = os.path.join(main_dir, dataset)
        os.makedirs(dataset_dir)
        os.makedirs(os.path.join(dataset_dir, "img"))

        # 源文件路径
        source_jsonl = f"/mnt/sda/minyu/Dataset/full/dataset/{dataset}/train.jsonl"
        source_img_dir = f"/mnt/sda/minyu/Dataset/full/dataset/{dataset}/img"

        # 检查源文件是否存在
        if not os.path.exists(source_jsonl):
            print(f"警告: 源文件不存在: {source_jsonl}")
            continue

        if not os.path.exists(source_img_dir):
            print(f"警告: 源图片目录不存在: {source_img_dir}")
            continue

        try:
            # 读取JSONL文件
            data = []
            with open(source_jsonl, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    try:
                        line = line.strip()
                        if line:
                            item = json.loads(line)
                            data.append(item)
                    except json.JSONDecodeError as e:
                        print(f"警告: 第{line_num}行JSON解析失败: {e}")
                        continue

            print(f"  读取到 {len(data)} 条数据")

            # 取前100条数据
            selected_data = data[:100]
            print(f"  选择前 {len(selected_data)} 条数据")

            # 写入新的JSONL文件
            output_jsonl = os.path.join(dataset_dir, "train.jsonl")
            with open(output_jsonl, 'w', encoding='utf-8') as f:
                for item in selected_data:
                    f.write(json.dumps(item, ensure_ascii=False) + '\n')

            print(f"  已保存到: {output_jsonl}")

            # 复制对应的图片
            copied_count = 0
            for item in selected_data:
                # 获取图片文件名
                img_filename = None
                if 'img' in item:
                    img_filename = os.path.basename(item['img'])
                elif 'image' in item:
                    img_filename = os.path.basename(item['image'])

                if img_filename:
                    source_img_path = os.path.join(source_img_dir, img_filename)
                    target_img_path = os.path.join(dataset_dir, "img", img_filename)

                    if os.path.exists(source_img_path):
                        shutil.copy2(source_img_path, target_img_path)
                        copied_count += 1
                    else:
                        print(f"    警告: 图片不存在: {source_img_path}")
                else:
                    print(f"    警告: 无法获取图片文件名: {item}")

            print(f"  已复制 {copied_count} 张图片")

        except Exception as e:
            print(f"  错误: 处理数据集 {dataset} 时发生错误: {e}")
            continue

    print(f"\n数据集创建完成！输出目录: {main_dir}")

    # 显示最终结构
    print("\n最终目录结构:")
    for root, dirs, files in os.walk(main_dir):
        level = root.replace(main_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")


def verify_dataset():
    """验证创建的数据集"""
    print("\n验证数据集...")

    main_dir = "dataset_100"
    if not os.path.exists(main_dir):
        print("错误: 数据集目录不存在")
        return

    for dataset in ["FHM", "MAMI", "HarM"]:
        dataset_dir = os.path.join(main_dir, dataset)
        if not os.path.exists(dataset_dir):
            print(f"警告: 数据集 {dataset} 目录不存在")
            continue

        # 检查JSONL文件
        jsonl_path = os.path.join(dataset_dir, "train.jsonl")
        if os.path.exists(jsonl_path):
            with open(jsonl_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"{dataset}: JSONL文件包含 {len(lines)} 行")
        else:
            print(f"{dataset}: JSONL文件不存在")

        # 检查图片目录
        img_dir = os.path.join(dataset_dir, "img")
        if os.path.exists(img_dir):
            img_files = [f for f in os.listdir(img_dir) if
                         f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
            print(f"{dataset}: 图片目录包含 {len(img_files)} 张图片")
        else:
            print(f"{dataset}: 图片目录不存在")


if __name__ == "__main__":
    print("开始创建数据集...")
    create_dataset_100()
    verify_dataset()