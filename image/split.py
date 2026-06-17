import os
import shutil
import pandas as pd
from pathlib import Path

def classify_images_by_metaphor():
    # 文件路径配置
    excel_path = r"C:\Users\AA\OneDrive\桌面\赛道七project\label\英文训练集标签.xlsx"
    image_folder = r"C:\Users\AA\OneDrive\桌面\赛道七project\image\英文训练集图片"
    
    # 输出文件夹
    output_base = r"C:\Users\AA\OneDrive\桌面\赛道七project\classified_images"
    no_metaphor_folder = os.path.join(output_base, "no_metaphor")  # 值为0
    has_metaphor_folder = os.path.join(output_base, "has_metaphor")  # 值为1
    
    # 创建输出文件夹
    os.makedirs(no_metaphor_folder, exist_ok=True)
    os.makedirs(has_metaphor_folder, exist_ok=True)
    
    # 读取Excel数据
    try:
        df = pd.read_excel(excel_path)
        print(f"成功读取Excel文件，共{len(df)}条记录")
    except Exception as e:
        print(f"读取Excel文件失败: {e}")
        return
    
    # 获取所有支持的图片格式
    supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    
    # 统计信息
    success_count = 0
    fail_count = 0
    not_found_images = []
    
    # 遍历每一行数据
    for index, row in df.iterrows():
        picture_name = str(row['picture']).strip()
        has_metaphor = row['是否有隐喻']
        
        # 确定目标文件夹
        if has_metaphor == 0:
            target_folder = no_metaphor_folder
            metaphor_type = "无隐喻"
        elif has_metaphor == 1:
            target_folder = has_metaphor_folder
            metaphor_type = "有隐喻"
        else:
            print(f"警告: 第{index+2}行的'是否有隐喻'字段值为{has_metaphor}，跳过处理")
            fail_count += 1
            continue
        
        # 查找图片文件（支持多种格式）
        found = False
        for ext in supported_formats:
            # 尝试不同的文件名组合
            possible_names = [
                os.path.join(image_folder, picture_name + ext),
                os.path.join(image_folder, picture_name),
                os.path.join(image_folder, picture_name.lower() + ext),
                os.path.join(image_folder, picture_name.upper() + ext)
            ]
            
            for img_path in possible_names:
                if os.path.exists(img_path) and os.path.isfile(img_path):
                    # 复制或移动图片
                    target_path = os.path.join(target_folder, os.path.basename(img_path))
                    
                    # 处理重名文件
                    if os.path.exists(target_path):
                        base, ext_name = os.path.splitext(os.path.basename(img_path))
                        counter = 1
                        while os.path.exists(target_path):
                            new_name = f"{base}_{counter}{ext_name}"
                            target_path = os.path.join(target_folder, new_name)
                            counter += 1
                    
                    try:
                        # 使用shutil.copy2保留文件元数据，如需移动改为shutil.move
                        shutil.copy2(img_path, target_path)
                        print(f"✓ 成功分类: {picture_name} -> {metaphor_type}文件夹")
                        success_count += 1
                        found = True
                        break
                    except Exception as e:
                        print(f"✗ 复制文件失败 {picture_name}: {e}")
                        fail_count += 1
                        found = True
                        break
            
            if found:
                break
        
        if not found:
            print(f"✗ 未找到图片: {picture_name} (支持格式: {', '.join(supported_formats)})")
            not_found_images.append(picture_name)
            fail_count += 1
    
    # 输出统计信息
    print("\n" + "="*50)
    print("分类完成！统计信息：")
    print(f"成功处理: {success_count} 个文件")
    print(f"失败/未找到: {fail_count} 个文件")
    
    if not_found_images:
        print(f"\n未找到的图片列表 (共{len(not_found_images)}个):")
        for img in not_found_images[:20]:  # 只显示前20个
            print(f"  - {img}")
        if len(not_found_images) > 20:
            print(f"  ... 还有{len(not_found_images)-20}个未显示")
        
        # 将未找到的图片列表保存到文件
        not_found_file = os.path.join(output_base, "not_found_images.txt")
        with open(not_found_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(not_found_images))
        print(f"\n完整的未找到图片列表已保存到: {not_found_file}")
    
    print(f"\n分类结果保存在:")
    print(f"  无隐喻图片: {no_metaphor_folder}")
    print(f"  有隐喻图片: {has_metaphor_folder}")

if __name__ == "__main__":
    classify_images_by_metaphor()