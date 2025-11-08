import pandas as pd
import re

filepath=r"D:/Ducuments/Code/Python/Programs/Biliaw/data/鬼畜_comments.csv"

def clean_chinese_characters(filepath):
    # 定义一个函数来保留中文字符
    def keep_chinese_characters(text):
        # 使用正则表达式匹配中文字符
        chinese_characters = re.findall(r'[\u4e00-\u9fff]+', text)
        # 读取停用词文件
        with open('hit_stopwords.txt', 'r', encoding='utf-8') as f:
            stopwords = [word.strip() for word in f.readlines()]
        # 将中文字符分词并去除停用词
        words = [word for word in ''.join(chinese_characters).split() if word not in stopwords]
        # 将处理后的词语连接起来
        return ''.join(words)

    # 读取CSV文件
    data = pd.read_csv(filepath)

    # 删除整行重复的评论信息
    data.drop_duplicates(subset='评论', keep='first', inplace=True)

    # 清理'评论内容'列，只保留中文字符
    data['评论'] = data['评论'].apply(keep_chinese_characters)

    # 将清理后的DataFrame写入新的CSV文件
    cleaned_filepath = filepath.replace( '.csv','_cl.csv')
    data.to_csv(cleaned_filepath, index=False, encoding='utf-8-sig')

    return cleaned_filepath

clean_chinese_characters(filepath) # 你可以保留或注释掉这行测试代码