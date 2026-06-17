import json
import re
from pathlib import Path

def update_prompt_chinese(original_value):
    """在中文提示词中插入文字转录结果"""
    insert_text = "图片中的文字转录结果为：text。\n\n"
    pattern = r'(请完成以下两个判断：)'
    new_value = re.sub(pattern, insert_text + r'\1', original_value, count=1)
    new_value = re.sub(r'\n{3,}', '\n\n', new_value)
    return new_value

def update_prompt_english(original_value):
    """在英文提示词中插入文字转录结果"""
    insert_text = "The transcription result of the text in the image is: text.\n\n"
    pattern = r'(Please complete the following two judgments:)'
    new_value = re.sub(pattern, insert_text + r'\1', original_value, count=1)
    new_value = re.sub(r'\n{3,}', '\n\n', new_value)
    return new_value

def detect_language(value):
    """检测提示词是中文还是英文"""
    if '请完成以下两个判断' in value:
        return 'chinese'
    elif 'Please complete the following two judgments' in value:
        return 'english'
    else:
        return 'chinese'

def process_single_item(item):
    """处理单个数据项（字典）"""
    for conv in item.get('conversations', []):
        if conv.get('from') == 'human':
            old_value = conv['value']
            language = detect_language(old_value)
            
            if language == 'chinese':
                new_value = update_prompt_chinese(old_value)
            else:
                new_value = update_prompt_english(old_value)
            
            conv['value'] = new_value
            break
    return item

def process_json_file(input_path, output_path):
    """处理单个 JSON 文件"""
    print(f"📖 正在读取: {input_path.name}")
    
    with open(input_path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    
    new_data = [process_single_item(item) for item in data]
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已保存: {output_path.name}")

def process_folder(input_folder, output_folder):
    """批量处理文件夹内所有 JSON 文件"""
    input_dir = Path(input_folder)
    output_dir = Path(output_folder)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 只处理原始文件，跳过 _new 文件
    json_files = [f for f in input_dir.glob("*.json") 
                  if not f.stem.endswith('_new')]
    
    if not json_files:
        print(f"⚠️ 未找到需要处理的 JSON 文件")
        return
    
    print(f"📁 找到 {len(json_files)} 个文件需要处理")
    
    for json_file in json_files:
        output_path = output_dir / f"{json_file.stem}_new.json"
        process_json_file(json_file, output_path)
    
    print(f"\n🎉 完成！输出到: {output_dir}")

if __name__ == "__main__":
    # 中文和英文数据都在同一个文件夹
    input_folder = "C:\\Users\\AA\\OneDrive\\桌面\\赛道七project\\output"
    
    # 输出到不同文件夹（可选，也可以输出到同一个）
    chinese_output = "C:\\Users\\AA\\OneDrive\\桌面\\赛道七project\\output_chinese_new"
    english_output = "C:\\Users\\AA\\OneDrive\\桌面\\赛道七project\\output_english_new"
    
    # 创建输出文件夹
    Path(chinese_output).mkdir(parents=True, exist_ok=True)
    Path(english_output).mkdir(parents=True, exist_ok=True)
    
    # 获取所有需要处理的文件
    input_dir = Path(input_folder)
    all_files = [f for f in input_dir.glob("*.json") if not f.stem.endswith('_new')]
    
    # 分离中文和英文文件
    chinese_files = []
    english_files = []
    
    for file in all_files:
        # 根据文件名判断（包含 _cn 或没有 _en 的可能是中文）
        if '_cn' in file.stem or ('_en' not in file.stem and 'mixed' not in file.stem):
            chinese_files.append(file)
        elif '_en' in file.stem:
            english_files.append(file)
        else:
            # 对于 mixed 文件，需要读取内容判断
            chinese_files.append(file)  # 默认当作中文
    
    print("=" * 50)
    print(f"处理中文数据 ({len(chinese_files)} 个文件)...")
    print("=" * 50)
    for file in chinese_files:
        output_path = Path(chinese_output) / f"{file.stem}_new.json"
        process_json_file(file, output_path)
    
    print("\n" + "=" * 50)
    print(f"处理英文数据 ({len(english_files)} 个文件)...")
    print("=" * 50)
    for file in english_files:
        output_path = Path(english_output) / f"{file.stem}_new.json"
        process_json_file(file, output_path)
    
    print("\n🎉 全部完成！")