import json

# 原始文件路径
input_file = "/home/minyu/LLM/SymbolEvolver/output/MAMI/MAMI_retrieved_results.json"
# 新文件路径
output_file = "/home/minyu/LLM/SymbolEvolver/output/MAMI/MAMI_retrieved_results2.json"

# 读取 json 文件
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

# 假设 data 是一个列表，取前100条
top100 = data[:100]

# 保存为新的 json 文件
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(top100, f, ensure_ascii=False, indent=4)

print(f"已保存前100条到 {output_file}")
