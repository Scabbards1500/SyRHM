
import json
import os
import sys
import argparse
from pathlib import Path

from config import DatasetConfig


def is_empty_or_error(item):
    """检查item是否为空输出或包含错误"""
    print(item)
    # 检查错误信息
    item_str = json.dumps(item, ensure_ascii=False)
    if "ERROR: Could not translate" in item_str:
        return True

    # 检查Translated Premise
    if "Translated Premise" in item:
        premise = item["Translated Premise"]

        # 检查related_img字段
        for key in ["related_img1", "related_img2", "related_img3"]:
            if key in premise and isinstance(premise[key], list) and len(premise[key]) == 0:
                return True

        # 检查dataset_content
        if "dataset_content" in premise and isinstance(premise["dataset_content"], list) and len(
                premise["dataset_content"]) == 0:
            return True

    # 检查Translated Statement
    if "Translated Statement" in item:
        statement = item["Translated Statement"]

        if "query_meme" in statement:
            query_meme = statement["query_meme"]
            for key in ["text", "elements", "description"]:
                if key in query_meme and isinstance(query_meme[key], list) and len(query_meme[key]) == 0:
                    return True

        if "question" in statement and isinstance(statement["question"], list) and len(statement["question"]) == 0:
            return True

    return False


def clean_file(file_path):
    """清理单个JSON文件"""
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return 0, 0

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            print(f"错误: {file_path} 不是JSON数组格式")
            return 0, 0

        original_count = len(data)

        cleaned_data = [item for item in data if not is_empty_or_error(item)]
        removed_count = original_count - len(cleaned_data)

        print(f"  {os.path.basename(file_path)}: {original_count} -> {len(cleaned_data)} (删除 {removed_count})")


        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

        return removed_count, len(cleaned_data)

    except Exception as e:
        print(f"  处理文件 {file_path} 时发生错误: {e}")
        return 0, 0


def clean_dataset(dataset_name):
    """清理指定数据集的所有输出文件"""
    print(f"清理数据集: {dataset_name}")

    try:
        config = DatasetConfig(dataset_name, "train")
    except Exception as e:
        print(f"创建数据集配置失败: {e}")
        return

    # 需要清理的文件
    files_to_clean = [
        # config.parsed_output,
        # config.retrieved_output,
        config.translated_output,
        # config.planned_output,
        # config.solved_output,
    ]

    total_removed = 0
    total_kept = 0

    for file_path in files_to_clean:
        file_path =  os.path.join("../", file_path)
        if os.path.exists(file_path):
            removed, kept = clean_file(file_path)
            total_removed += removed
            total_kept += kept

    print(f"总计: 删除 {total_removed} 项, 保留 {total_kept} 项")


def main():
    parser = argparse.ArgumentParser(description="清理SymbolEvolver项目输出文件")
    parser.add_argument("--dataset", default="MultiOff",choices=["FHM", "MAMI", "HarM","MultiOff"])

    args = parser.parse_args()

    clean_dataset(args.dataset)


if __name__ == "__main__":
    main()