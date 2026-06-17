import json
import re

def clean_data_item(data_list):
    """
    批量处理数据集，删除human对话value中第一次出现的指定文本："图片中的文字转录结果为：“”\n\n"
    :param data_list: 完整数据集列表，每条是样例字典
    :return: 清洗后的数据集列表
    """
    target_text = "图片中的文字转录结果为：“”\n\n"
    cleaned_dataset = []
    
    for item in data_list:
        convs = item.get("conversations", [])
        new_convs = []
        for conv in convs:
            if conv["from"] == "human":
                # 只删除第一次匹配到的目标文本
                new_value = conv["value"].replace(target_text, "", 1)
                new_conv = {"from": conv["from"], "value": new_value}
                new_convs.append(new_conv)
            else:
                # gpt对话内容不变
                new_convs.append(conv)
        # 重构单条数据
        new_item = {
            "picture": item["picture"],
            "conversations": new_convs,
            "images": item["images"]
        }
        cleaned_dataset.append(new_item)
    return cleaned_dataset


if __name__ == "__main__":
    # ========== 配置区，按需修改 ==========
    input_json_path = "C:\\Users\\AA\\OneDrive\\桌面\\赛道七project\\output_final\\val_conversations_cn_new_final_fixed.json"   # 你的原始数据集文件路径
    output_json_path = "C:\\Users\\AA\\OneDrive\\桌面\\赛道七project\\output_final\\val_conversations_cn_new_final_fixed.json"# 清洗后输出保存路径
    # ======================================
    
    # 1. 读取原始json文件
    with open(input_json_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)
    
    # 2. 执行清洗逻辑
    result_dataset = clean_data_item(dataset)
    
    # 3. 保存清洗完成的数据
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(result_dataset, f, ensure_ascii=False, indent=2)
    
    print(f"处理完成！原始文件：{input_json_path}，清洗后文件已保存至：{output_json_path}")