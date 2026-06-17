import json
import os

# 获取当前脚本所在目录
script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, 'train_conversations.json')  # 注意拼写是 conversations

# 旧的英文提示文本（根据你的 JSON 文件中的实际内容）
old_text = '</tr>Please judge the metaphor, sentiment, and intensity of this image.'

# 新的中文提示文本
new_text = """你是一位多模态情感分析与隐喻识别专家。请分析一张与 "职场女性性别歧视" 主题相关的图像（图像可能来自中文或英文场景），请重点关注图像是否通过视觉符号、物体替代、场景暗示、夸张对比或象征映射等方式，隐含表达与职场中女性性别歧视相关的含义。

请完成以下两个判断：
1. 隐喻识别：判断图像中是否存在隐喻表达。
2. 情感分类：判断图像传达的情感倾向及情感强度。

标签说明如下：
- metaphor: 0 = 无隐喻，1 = 有隐喻
- sentiment: 1 = 消极，2 = 中性，3 = 积极
- intensity: 1 = 高强度，2 = 中强度，3 = 低强度

请严格按照以下格式输出结果：
metaphor: X; sentiment: Y; intensity: Z

不要输出解释、分析过程、推理步骤或任何额外文本。"""

# 检查文件是否存在
if not os.path.exists(json_path):
    print(f"错误：找不到文件 {json_path}")
    print("请确保文件名为 train_conversations.json 且与脚本在同一目录")
    exit(1)

# 读取 JSON 文件
with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 遍历并替换
count = 0
for item in data:
    for conv in item.get('conversations', []):
        if conv.get('from') == 'human' and conv.get('value') == old_text:
            conv['value'] = new_text
            count += 1

# 保存修改后的 JSON 文件
output_path = os.path.join(script_dir, 'train_conversations_updated.json')
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"替换完成！共修改了 {count} 条记录")
print(f"新文件已保存为 {output_path}")