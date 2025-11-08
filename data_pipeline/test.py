import pandas as pd
from transformers import BertTokenizer, BertForSequenceClassification
import torch

# 全局只加载一次模型和分词器
MODEL_PATH = 'bert_train'
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
tokenizer = BertTokenizer.from_pretrained(MODEL_PATH)
model = BertForSequenceClassification.from_pretrained(MODEL_PATH)
model.to(DEVICE)
model.eval()

def predict_sentiment(texts, batch_size=64):
    results = []
    with torch.no_grad():
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            encodings = tokenizer(batch_texts, padding=True, truncation=True, max_length=256, return_tensors="pt")
            input_ids = encodings["input_ids"].to(DEVICE)
            attention_mask = encodings["attention_mask"].to(DEVICE)
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=1).cpu().numpy()
            results.extend(preds)
    return results

def analyze_sentiment(filepath, save_file, model_path=None):
    # model_path参数保留兼容性，但实际用全局加载的模型
    data = pd.read_csv(filepath, names=['性别','时间','点赞','评论','IP属地','二级评论条数','等级'], header=0,usecols=[0, 1, 2, 3, 4,5,6])
    comments = data['评论'].astype(str).tolist()

    preds = predict_sentiment(comments)
    id2label = {0: "负向", 1: "正向", 2: "中向"}
    data['BERT标签'] = [id2label[x] for x in preds]

    data.to_csv(save_file, index=False, encoding='utf-8-sig')
    return save_file

if __name__ == "__main__":
    analyze_sentiment(
        "comments/影视_comments_cl.csv",
        "comments/影视_comments_tr.csv",
        "bert_train"
    )

import pandas as pd
import os
import json


# (您在文件顶部定义的函数，如 clean_ip, transform_level 等，保持不变)
# ... (您的辅助函数) ...

def run_clean(input_inf_file, output_cl_file):
    """
    执行单次清洗任务的入口。

    Args:
        input_inf_file (str): 爬虫生成的原始 _inf.csv 文件路径
        output_cl_file (str): 清洗后输出的 _cl.csv 文件路径
    """
    print(f"--- [Cleaner] 开始清洗: {input_inf_file} ---")
    try:
        if not os.path.exists(input_inf_file):
            print(f"错误：找不到输入文件 {input_inf_file}")
            return False

        # (这里是您脚本中的核心清洗逻辑)
        # data = pd.read_csv(input_inf_file)
        # ... (执行您的各种 apply 函数) ...
        # data_cl = ...

        # --- 模拟清洗过程 ---
        # 假设您的清洗逻辑是这样的：
        data = pd.read_csv(input_inf_file)
        # (假设您有一系列清洗函数...)
        # data['IP属地'] = data['IP属地'].apply(clean_ip_func)
        # data['等级'] = data['等级'].apply(transform_level_func)
        data_cl = data.dropna()  # 示例：删除空值
        print(f"清洗完成，处理了 {len(data)} 条数据，剩余 {len(data_cl)} 条。")
        # --- 模拟结束 ---

        data_cl.to_csv(output_cl_file, index=False, encoding='utf-8-sig')
        print(f"--- [Cleaner] 清洗完成，已保存到: {output_cl_file} ---")
        return True

    except Exception as e:
        print(f"--- [Cleaner] 发生严重错误: {e} ---")
        return False


if __name__ == "__main__":
    # 保留您原有的主程序逻辑
    # 它读取 config.json 来决定处理哪个文件

    print("--- [Cleaner] 以独立模式运行 ---")
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            filename = config.get('filename')  # e.g., '动画'

        if not filename:
            raise ValueError("config.json 中未找到 'filename' 键")

        # 根据 config 构建文件路径
        input_file = f"comments/{filename}_comments_inf.csv"
        output_file = f"comments/{filename}_comments_inf_cl.csv"

        # 调用新的主函数
        run_clean(input_file, output_file)

    except Exception as e:
        print(f"独立运行 Data_cleaning.py 失败: {e}")