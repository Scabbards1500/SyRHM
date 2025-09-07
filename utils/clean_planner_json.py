#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理JSONL文件，移除Step by Step Plan中包含错误信息的条目
参考原有的清理脚本，专门处理planner输出中的错误
"""

import json
import os
import sys
import argparse
from pathlib import Path


def is_planner_error(item):
    """检查item的Step by Step Plan是否包含错误信息"""
    # 检查Step by Step Plan字段
    if "Step by Step Plan" in item:
        step_plan = item["Step by Step Plan"]

        # 检查是否是列表且包含错误信息
        if (isinstance(step_plan, list) and
                len(step_plan) == 1 and
                step_plan[0] == "ERROR: Could not generate step-by-step plan"):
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

        # 过滤掉包含planner错误的条目
        cleaned_data = [item for item in data if not is_planner_error(item)]
        removed_count = original_count - len(cleaned_data)

        print(f"  {os.path.basename(file_path)}: {original_count} -> {len(cleaned_data)} (删除 {removed_count})")

        # 写回清理后的数据
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

        return removed_count, len(cleaned_data)

    except Exception as e:
        print(f"  处理文件 {file_path} 时发生错误: {e}")
        return 0, 0


def clean_planner_output(input_file, output_file=None):
    """清理planner输出文件"""
    print(f"清理planner输出文件: {input_file}")

    if not os.path.exists(input_file):
        print(f"输入文件不存在: {input_file}")
        return

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            print(f"错误: {input_file} 不是JSON数组格式")
            return

        original_count = len(data)

        # 过滤掉包含planner错误的条目
        cleaned_data = [item for item in data if not is_planner_error(item)]
        removed_count = original_count - len(cleaned_data)

        print(f"原始条目数: {original_count}")
        print(f"清理后条目数: {len(cleaned_data)}")
        print(f"删除的条目数: {removed_count}")

        # 确定输出文件路径
        if output_file is None:
            # 如果没有指定输出文件，则覆盖原文件
            output_file = input_file
            print(f"将覆盖原文件: {output_file}")
        else:
            print(f"输出到文件: {output_file}")

        # 写回清理后的数据
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

        print(f"清理完成！")

    except Exception as e:
        print(f"处理文件时发生错误: {e}")


def main():
    parser = argparse.ArgumentParser(description="清理SymbolEvolver项目planner输出文件中的错误条目")
    parser.add_argument("--input", "-i", required=True, help="输入JSON文件路径")
    parser.add_argument("--output", "-o", help="输出JSON文件路径（如果不指定则覆盖原文件）")

    args = parser.parse_args()

    clean_planner_output(args.input, args.output)


if __name__ == "__main__":
    # 如果没有命令行参数，使用默认路径
    if len(sys.argv) == 1:
        input_file = "/home/minyu/LLM/SymbolEvolver/output/FHM/FHM_planner_output.json"
        output_file = "/home/minyu/LLM/SymbolEvolver/output/FHM/FHM_planner_output_cleaned.json"
        clean_planner_output(input_file, output_file)
    else:
        main()