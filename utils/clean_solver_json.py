#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理solver输出文件，删除solution字段为空的条目
"""

import json
import os
import re


def clean_solver_file(input_file: str, output_file: str):
    """
    清理solver输出文件，删除solution字段为空的条目。
    支持JSON数组格式和JSONL格式。

    Args:
        input_file (str): 输入solver输出文件路径。
        output_file (str): 输出清理后的文件路径。
    """
    removed_count = 0
    total_count = 0

    print(f"开始清理文件: {input_file}")
    print(f"输出文件路径: {output_file}")

    # 读取文件内容
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read().strip()

    data = None

    # 尝试解析为JSON数组
    try:
        data = json.loads(content)
        if not isinstance(data, list):
            print("错误: 文件不是JSON数组格式")
            return
        print(f"成功解析为JSON数组，包含 {len(data)} 个条目")
    except json.JSONDecodeError:
        print("无法解析为JSON数组，尝试解析为JSONL格式...")
        # 如果JSON数组解析失败，尝试JSONL格式
        data = []
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    data.append(item)
                except json.JSONDecodeError:
                    print(f"  警告: 无法解析行 {line_num}，跳过")
                    continue

    total_count = len(data)
    cleaned_data = []

    # 处理每个条目
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            print(f"  警告: 条目 {i + 1} 不是字典类型，跳过")
            continue

        # 检查solution字段是否为空
        if "solution" in item:
            solution = item["solution"]
            # 检查solution是否为空（None, [], 或 ""）
            if solution is None or solution == [] or solution == "":
                removed_count += 1
                print(f"  移除 item (id: {item.get('id', 'unknown')})，因为 solution 为空")
            else:
                cleaned_data.append(item)
        else:
            # 如果没有solution字段，也保留该条目
            print(f"  警告: item (id: {item.get('id', 'unknown')}) 缺少solution字段，但保留该条目")
            cleaned_data.append(item)

    # 保存清理后的数据
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

    print(f"\n清理完成。总共处理 {total_count} 个条目，移除 {removed_count} 个条目。")
    print(f"清理后的数据已保存到: {output_file}")


def clean_all_solver_files():
    """
    清理所有数据集的solver输出文件
    """
    datasets = ['FHM']  # , 'HarM', 'HarM-P', 'MultiOff', 'MAMI']

    for dataset in datasets:
        input_file = f"../output/{dataset}/{dataset}_solver_output.json"
        output_file = f"../output/{dataset}/{dataset}_solver_output_cleaned.json"

        if os.path.exists(input_file):
            print(f"\n=== 处理 {dataset} 数据集 ===")
            clean_solver_file(input_file, output_file)
        else:
            print(f"文件不存在，跳过: {input_file}")


if __name__ == "__main__":
    # 如果要清理所有数据集的solver文件，取消下面的注释
    print("\n=== 开始清理所有数据集的solver文件 ===")
    clean_all_solver_files()