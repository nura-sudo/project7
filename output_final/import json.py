import json
import re

# 配置文件路径
input_path = r"C:\Users\AA\OneDrive\桌面\赛道七project\output_final\val_conversations_cn_new_final_fixed.json"
output_path = r"C:\Users\AA\OneDrive\桌面\赛道七project\output_final\val_conversations_fixed_result.json"

def remove_empty_transcript(text):
    # 正则匹配整行空转录内容，直接删除
    # 匹配：图片中的文字转录结果为：“” 前后带换行的完整行
    pattern = r'\n图片中的文字转录结果为：“”'
    # 先匹配换行在前的情况
    res = re.sub(pattern, "", text)
    # 匹配文本开头就是空转录行的极端情况
    pattern_start = r'^图片中的文字转录结果为：“”\n'
    res = re.sub(pattern_start, "", res)
    return res

# 读取原始json
with open(input_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# 遍历每一条数据处理value字段
new_data = []
for item in data:
    if "value" in item and isinstance(item["value"], str):
        item["value"] = remove_empty_transcript(item["value"])
    new_data.append(item)

# 写入新文件
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(new_data, f, ensure_ascii=False, indent=2)

print(f"处理完成！\n输出文件：{output_path}")