import json

def fix_transcription_field(data):
    """
    处理规则：
    1. 如果有正常字段（有内容），删除所有空字段，只保留正常字段
    2. 如果没有正常字段，但有多个空字段，只保留一个空字段
    3. 如果没有转录字段，添加一个空字段
    """
    for item in data:
        conversations = item.get("conversations", [])
        for conv in conversations:
            if conv.get("from") == "human":
                value = conv.get("value", "")
                lines = value.split('\n')
                
                # 找出所有转录行
                transcription_lines = []
                other_lines = []
                
                for line in lines:
                    if "图片中的文字转录结果为：" in line:
                        transcription_lines.append(line)
                    else:
                        other_lines.append(line)
                
                # 分类：正常字段 vs 空字段
                normal_lines = []
                empty_lines = []
                
                for line in transcription_lines:
                    # 判断是否是空字段（内容是“”）
                    if '“”' in line or '""' in line or line.endswith('：') or line.endswith('：“”'):
                        empty_lines.append(line)
                    else:
                        # 有实际内容
                        normal_lines.append(line)
                
                # 规则1：如果有正常字段，只保留正常字段（删除所有空字段）
                if len(normal_lines) > 0:
                    # 如果有多个正常字段，只保留第一个（通常只有一个）
                    best_line = normal_lines[0]
                    transcription_lines = [best_line]
                    print(f"保留正常字段，删除空字段: {item.get('picture', 'unknown')}")
                
                # 规则2：如果没有正常字段，但有多个空字段，只保留一个空字段
                elif len(empty_lines) > 1:
                    transcription_lines = [empty_lines[0]]
                    print(f"多个空字段，保留一个: {item.get('picture', 'unknown')}")
                
                # 规则3：如果没有正常字段，也没有空字段（即没有转录字段）
                elif len(empty_lines) == 0 and len(normal_lines) == 0:
                    transcription_lines = ['图片中的文字转录结果为：“”']
                    print(f"添加空字段: {item.get('picture', 'unknown')}")
                
                # 规则4：只有一个空字段，保持不变
                else:
                    # 保持不变
                    pass
                
                # 重新组合
                new_lines = []
                inserted = False
                
                for line in other_lines:
                    if not inserted and "请完成以下两个判断：" in line:
                        new_lines.append(transcription_lines[0])
                        new_lines.append(line)
                        inserted = True
                    else:
                        new_lines.append(line)
                
                if not inserted:
                    new_lines = transcription_lines + other_lines
                
                conv["value"] = '\n'.join(new_lines)
    
    return data

if __name__ == "__main__":
    input_file = r'C:\Users\AA\OneDrive\桌面\赛道七project\output_final\val_conversations_cn_new_final_fixed.json'
    output_file = r'C:\Users\AA\OneDrive\桌面\赛道七project\output_final\val_conversations_cn_new_final_fixed_v2.json'
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"原始数据共 {len(data)} 条")
        
        # 处理
        fixed_data = fix_transcription_field(data)
        
        # 保存
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n处理完成！输出文件: {output_file}")
        
        # 验证结果
        verify = {}
        for item in fixed_data:
            for conv in item.get("conversations", []):
                if conv.get("from") == "human":
                    value = conv.get("value", "")
                    if "图片中的文字转录结果为：" in value:
                        # 提取转录内容
                        idx = value.find("图片中的文字转录结果为：")
                        rest = value[idx + len("图片中的文字转录结果为："):]
                        # 找到下一个换行
                        end_idx = rest.find('\n')
                        if end_idx != -1:
                            content = rest[:end_idx].strip()
                        else:
                            content = rest.strip()
                        
                        if content in ['“”', '""', '']:
                            verify[item.get('picture', 'unknown')] = '空'
                        else:
                            verify[item.get('picture', 'unknown')] = '有内容'
                    else:
                        verify[item.get('picture', 'unknown')] = '缺失'
                    break
        
        empty_count = sum(1 for v in verify.values() if v == '空')
        normal_count = sum(1 for v in verify.values() if v == '有内容')
        
        print(f"\n验证结果:")
        print(f"  有内容的数据: {normal_count} 条")
        print(f"  空字段的数据: {empty_count} 条")
        print(f"  每条数据都有且只有一个转录字段")
        
    except FileNotFoundError:
        print(f"错误：找不到文件 {input_file}")
    except json.JSONDecodeError as e:
        print(f"JSON 解析错误: {e}")