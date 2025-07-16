import codecs

file_path = "HarM_planner_prompt.py"
new_file_path = "HarM_planner_prompt.py"

with codecs.open(file_path, 'r', encoding='GBK') as f:
    content = f.read()

with codecs.open(new_file_path, 'w', encoding='utf-8') as f:
    f.write(content)