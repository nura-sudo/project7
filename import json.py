import json
from pathlib import Path
import re

def load_ocr_mapping(ocr_file_path):
    with open(ocr_file_path, 'r', encoding='utf-8') as f:
        ocr_data = json.load(f)
    
    mapping = {}
    for item in ocr_data:
        pic_id = item['id']
        text = item['text']
        mapping[pic_id] = text
    
    print(f"📝 已加载 {len(mapping)} 条 OCR 映射")
    return mapping

def get_ocr_text(image_path, ocr_mapping):
    filename = Path(image_path).name
    pic_id = None
    
    # 提取 picture ID（如 CN992, EN718 等）
    match = re.search(r'(CN\d+|EN\d+)', filename, re.IGNORECASE)
    if match:
        pic_id = match.group(1).upper()
    
    # 直接匹配文件名
    for key, value in ocr_mapping.items():
        if key.lower() == filename.lower():
            return value, filename
    
    # 按 picture ID 匹配
    if pic_id:
        for key, value in ocr_mapping.items():
            if pic_id in key.upper():
                return value, filename
    
    return None, filename

def process_json_file(input_path, output_path, ocr_mapping, missing_log):
    print(f"\n📖 正在处理: {input_path.name}")
    
    with open(input_path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    
    new_data = []
    total = len(data)
    missing_in_this_file = []
    
    for idx, item in enumerate(data, 1):
        images = item.get('images', [])
        if not images:
            new_data.append(item)
            continue
        
        img_path = images[0]
        ocr_text, filename = get_ocr_text(img_path, ocr_mapping)
        picture_id = item.get('picture', 'unknown')
        
        if ocr_text is None:
            print(f"  ⚠️ [{idx}/{total}] {picture_id}: 未找到映射 - {filename}")
            missing_in_this_file.append((picture_id, filename))
            # 保持原样，不替换
            new_data.append(item)
            continue
        
        # 替换
        for conv in item.get('conversations', []):
            if conv.get('from') == 'human':
                old_value = conv['value']
                # 如果原 value 中没有 "图片中的文字转录结果为：" 这句话
                if '图片中的文字转录结果为：' not in old_value:
                    # 说明是旧格式，需要先插入句子
                    insert_text = f"图片中的文字转录结果为：{ocr_text}。\n\n"
                    pattern = r'(请完成以下两个判断：)'
                    new_value = re.sub(pattern, insert_text + r'\1', old_value, count=1)
                else:
                    # 直接替换
                    new_value = old_value.replace('图片中的文字转录结果为：text。', 
                                                   f'图片中的文字转录结果为：{ocr_text}。')
                conv['value'] = new_value
                break
        
        new_data.append(item)
        display_text = ocr_text[:40] + "..." if len(ocr_text) > 40 else ocr_text
        print(f"  ✅ [{idx}/{total}] {picture_id}: {display_text}")
    
    # 记录缺失的文件
    if missing_in_this_file:
        missing_log[input_path.name] = missing_in_this_file
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已保存: {output_path.name}")
    return len(missing_in_this_file)

def batch_process_folder(input_folder, output_folder, ocr_file_path):
    ocr_mapping = load_ocr_mapping(ocr_file_path)
    
    input_dir = Path(input_folder)
    output_dir = Path(output_folder)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    json_files = list(input_dir.glob("*.json"))
    if not json_files:
        print(f"⚠️ 未找到 JSON 文件")
        return
    
    print(f"📁 找到 {len(json_files)} 个 JSON 文件")
    
    missing_log = {}
    total_missing = 0
    
    for json_file in json_files:
        output_path = output_dir / f"{json_file.stem}_final.json"
        missing_count = process_json_file(json_file, output_path, ocr_mapping, missing_log)
        total_missing += missing_count
    
    # 输出缺失报告
    if missing_log:
        print("\n" + "=" * 50)
        print("⚠️ 以下图片在 OCR 映射中未找到：")
        print("=" * 50)
        for filename, items in missing_log.items():
            print(f"\n📄 {filename}:")
            for pic_id, img_name in items:
                print(f"   - {pic_id}: {img_name}")
        
        # 保存缺失报告到文件
        report_path = output_dir / "missing_ocr_mapping.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(missing_log, f, ensure_ascii=False, indent=2)
        print(f"\n📄 缺失报告已保存到: {report_path}")
    
    print(f"\n🎉 完成！成功处理 {len(json_files)} 个文件，{total_missing} 个图片缺失 OCR 映射")
    print(f"   输出到: {output_dir}")

# ============ 运行 ============
if __name__ == "__main__":
    ocr_file = "C:/Users/AA/OneDrive/桌面/赛道七project/ocr_results(1).json"
    input_folder = "C:/Users/AA/OneDrive/桌面/赛道七project/output_chinese_new"
    output_folder = "C:/Users/AA/OneDrive/桌面/赛道七project/output_final"
    
    batch_process_folder(input_folder, output_folder, ocr_file)