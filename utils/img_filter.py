import os
import json
from pathlib import Path

def extract_img_ids_from_folder(folder_path):
    """
    从指定文件夹中提取所有图片的ID（文件名去掉扩展名）

    Args:
        folder_path (str): 图片文件夹路径

    Returns:
        set: 包含所有图片ID的集合
    """
    img_ids = set()

    # 支持的图片扩展名
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff'}

    try:
        folder = Path(folder_path)
        if not folder.exists():
            print(f"错误：文件夹 {folder_path} 不存在")
            return img_ids

        for file_path in folder.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                # 提取文件名（去掉扩展名）作为ID
                img_id = file_path.stem
                img_ids.add(img_id)

        print(f"从文件夹 {folder_path} 中提取到 {len(img_ids)} 个图片ID")
        return img_ids

    except Exception as e:
        print(f"读取文件夹时出错：{e}")
        return img_ids

def filter_mami_data(mami_file_path, img_ids):
    """
    从MAMI JSON文件中过滤出与图片ID匹配的条目

    Args:
        mami_file_path (str): MAMI JSON文件路径
        img_ids (set): 图片ID集合

    Returns:
        list: 过滤后的数据列表
    """
    filtered_data = []

    try:
        with open(mami_file_path, 'r', encoding='utf-8') as f:
            mami_data = json.load(f)

        print(f"成功读取MAMI文件，共 {len(mami_data)} 条记录")

        # 过滤匹配的条目
        for item in mami_data:
            if 'img' in item:
                # 从img字段中提取ID（去掉.jpg等扩展名）
                item_img_id = Path(item['img']).stem
                if item_img_id in img_ids:
                    filtered_data.append(item)

        print(f"找到 {len(filtered_data)} 条匹配的记录")
        return filtered_data

    except FileNotFoundError:
        print(f"错误：文件 {mami_file_path} 不存在")
        return []
    except json.JSONDecodeError as e:
        print(f"错误：JSON文件格式错误 - {e}")
        return []
    except Exception as e:
        print(f"读取MAMI文件时出错：{e}")
        return []

def save_filtered_data(filtered_data, output_file_path):
    """
    将过滤后的数据保存到新的JSON文件

    Args:
        filtered_data (list): 过滤后的数据
        output_file_path (str): 输出文件路径
    """
    try:
        with open(output_file_path, 'w', encoding='utf-8') as f:
            json.dump(filtered_data, f, ensure_ascii=False, indent=2)

        print(f"成功保存过滤后的数据到 {output_file_path}")

    except Exception as e:
        print(f"保存文件时出错：{e}")

def main():
    """
    主函数：执行图片过滤和JSON生成流程
    """
    # 配置路径
    img_folder_path = r"D:\python\SymbolEvolver\dataset\MAMI\img"
    mami_file_path = r"D:\python\SymbolEvolver\output\MAMI_ori\MAMI_retrieved_results.json"
    output_file_path = r"D:\python\SymbolEvolver\output\MAMI\MAMI_retrieved_results.json"

    print("开始执行图片过滤任务...")
    print(f"图片文件夹：{img_folder_path}")
    print(f"MAMI文件：{mami_file_path}")
    print(f"输出文件：{output_file_path}")
    print("-" * 50)

    # 步骤1：从图片文件夹提取图片ID
    img_ids = extract_img_ids_from_folder(img_folder_path)

    if not img_ids:
        print("没有找到图片文件，程序退出")
        return

    # 显示前几个图片ID作为示例
    print(f"图片ID示例：{list(img_ids)[:5]}")
    print("-" * 50)

    # 步骤2：从MAMI文件中过滤匹配的数据
    filtered_data = filter_mami_data(mami_file_path, img_ids)

    if not filtered_data:
        print("没有找到匹配的数据，程序退出")
        return

    # 步骤3：保存过滤后的数据
    save_filtered_data(filtered_data, output_file_path)

    print("-" * 50)
    print("任务完成！")
    print(f"共处理 {len(img_ids)} 个图片ID")
    print(f"生成了 {len(filtered_data)} 条匹配记录")
    print(f"结果保存在：{output_file_path}")

if __name__ == "__main__":
    main()
