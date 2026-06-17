import os
import json

def find_json_file(root_dir, target_name="train_conversations.json"):
    for dirpath, _, filenames in os.walk(root_dir):
        if target_name in filenames:
            return os.path.join(dirpath, target_name)
    return None

root = os.path.expanduser("~") + "\\OneDrive"
json_path = find_json_file(root)

if not json_path:
    raise FileNotFoundError("没有找到 train_conversations.json")

print("找到文件：", json_path)

with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

changed = 0

for item in data:
    images = item.get("images", [])
    if not isinstance(images, list):
        continue

    fixed_images = []
    for img in images:
        if isinstance(img, str):
            old_img = img
            img = img.replace("中文训练集图片/中文训练集图片/", "中文训练集图片/")
            img = img.replace("\\\\", "/")
            img = img.replace("\\", "/")
            if img != old_img:
                changed += 1
            fixed_images.append(img)
        else:
            fixed_images.append(img)

    item["images"] = fixed_images

with open(json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"修复完成，共修改 {changed} 处路径。")