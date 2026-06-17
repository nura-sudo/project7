import os
import json
from openpyxl import load_workbook

# =========================
# 路径配置
# =========================
image_dir = r"C:\Users\AA\OneDrive\桌面\赛道七project\image\英文训练集图片"
excel_path = r"C:\Users\AA\OneDrive\桌面\赛道七project\label\英文训练集标签.xlsx"
output_path = r"C:\Users\AA\OneDrive\桌面\赛道七project\output\train_conversations(2).json"

# 常见图片后缀
image_suffixes = {
    ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tif", ".tiff", ".heic", ".heif"
}

# =========================
# 1. 扫描图片目录，建立映射
#    key: 不带后缀的文件名
#    value: 真实图片路径
# =========================
image_map = {}

for root, _, files in os.walk(image_dir):
    for filename in files:
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_suffixes:
            stem = os.path.splitext(filename)[0]
            full_path = os.path.join(root, filename)
            image_map[stem] = full_path

# 如果你希望连“带后缀的文件名”也能匹配，也顺手加进去
for root, _, files in os.walk(image_dir):
    for filename in files:
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_suffixes:
            full_path = os.path.join(root, filename)
            image_map[filename] = full_path

# =========================
# 2. 读取 Excel
# =========================
wb = load_workbook(excel_path, data_only=True)
ws = wb.active

# 读取表头
headers = {}
for col in range(1, ws.max_column + 1):
    val = ws.cell(row=1, column=col).value
    if val is not None:
        headers[str(val).strip()] = col

required_cols = ["picture", "是否有隐喻", "情感倾向", "情感强度"]
missing = [c for c in required_cols if c not in headers]
if missing:
    raise ValueError(f"Excel 缺少必要列: {missing}")

# =========================
# 3. 读取数据并生成结果
# =========================
records = []

for row in range(2, ws.max_row + 1):
    pic_name = ws.cell(row=row, column=headers["picture"]).value
    metaphor = ws.cell(row=row, column=headers["是否有隐喻"]).value
    sentiment = ws.cell(row=row, column=headers["情感倾向"]).value
    intensity = ws.cell(row=row, column=headers["情感强度"]).value

    if pic_name is None:
        continue

    pic_name = str(pic_name).strip()

    # 优先按“去后缀文件名”匹配
    image_path = image_map.get(os.path.splitext(pic_name)[0])

    # 如果 picture 列本身带后缀，也尝试直接匹配
    if image_path is None:
        image_path = image_map.get(pic_name)

    if image_path is None:
        print(f"跳过：未找到图片 {pic_name}")
        continue

    records.append({
        "picture": pic_name,
        "conversations": [
            {
                "from": "human",
                "value": "<image>Please judge the metaphor, sentiment, and intensity of this image."
            },
            {
                "from": "gpt",
                "value": f"metaphor: {metaphor}; sentiment: {sentiment}; intensity: {intensity}"
            }
        ],
        "images": [image_path.replace("\\", "/")]
    })

# =========================
# 4. 按文件名排序
#    这里按 picture 字段排序
# =========================
def sort_key(item):
    return str(item.get("picture", "")).lower()

records = sorted(records, key=sort_key)

# =========================
# 5. 保存 JSON
# =========================
os.makedirs(os.path.dirname(output_path), exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print(f"已生成 {len(records)} 条数据到: {output_path}")