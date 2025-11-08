import sys
import os
import subprocess
import pandas as pd
import time
import json

# --- 1. 导入我们重构后的脚本 ---
# 确保 data_pipeline 目录在 Python 路径中
# (如果 app.py 和 data_pipeline 在同一级，这通常不是问题)
try:
    import Data_crawler
    import Data_cleaning
    import bert_analysis
except ImportError:
    print("[Pipeline Runner] 错误：无法导入 Data_crawler, Data_cleaning, 或 bert_analysis。")
    print("请确保此脚本与它们位于同一目录中。")
    sys.exit(1)

# --- 2. 设置路径 ---
PIPELINE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(PIPELINE_DIR)
DATA_DIR = os.path.join(BASE_DIR, 'data')
TEMP_DIR = os.path.join(BASE_DIR, 'temp_data')
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def log(message):
    """一个简单的日志函数，用于跟踪进度"""
    print(f"[Pipeline Runner] {time.strftime('%Y-%m-%d %H:%M:%S')}: {message}")


def get_cookie_from_config():
    """从 config.json 或 bili_cookie.txt 读取 cookie"""
    # 优先尝试从 config.json (基于您上传的 Data_crawler.py)
    config_path = os.path.join(PIPELINE_DIR, 'config.json')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                if 'cookies_str' in config:
                    log("从 config.json 中加载 cookie。")
                    return config['cookies_str']
        except Exception as e:
            log(f"读取 config.json 出错: {e}")

    # 备选方案：尝试 bili_cookie.txt (基于您上传的 vedio.py)
    cookie_file_path = os.path.join(PIPELINE_DIR, 'bili_cookie.txt')
    if os.path.exists(cookie_file_path):
        try:
            with open(cookie_file_path, 'r', encoding='utf-8') as file:
                cookie_value = file.read().strip()
                if cookie_value:
                    log("从 bili_cookie.txt 中加载 cookie。")
                    return cookie_value
        except Exception as e:
            log(f"读取 bili_cookie.txt 出错: {e}")

    log("错误：在 config.json 或 bili_cookie.txt 中均未找到 cookie。")
    return None


def run_pipeline(bv_number, partition):
    """
    执行完整的数据处理管线
    """
    log(f"开始处理新任务: BV={bv_number}, 分区={partition}")

    # --- 3. 获取 Cookie ---
    cookie_value = get_cookie_from_config()
    if not cookie_value:
        log("无法获取 cookie，任务终止。")
        return

    # --- 4. 定义文件路径 ---
    timestamp = int(time.time())
    temp_inf_file = os.path.join(TEMP_DIR, f"{bv_number}_{timestamp}_inf.csv")
    temp_cl_file = os.path.join(TEMP_DIR, f"{bv_number}_{timestamp}_cl.csv")
    temp_tr_file = os.path.join(TEMP_DIR, f"{bv_number}_{timestamp}_tr.csv")
    main_data_file = os.path.join(DATA_DIR, f"{partition}_comments_tr.csv")

    try:
        # --- 5. 执行步骤 ---

        # 步骤 1: 爬虫
        success_crawl = Data_crawler.run_single_crawl(bv_number, cookie_value, temp_inf_file)
        if not success_crawl:
            raise Exception("爬虫步骤失败")

        # 步骤 2: 清洗
        success_clean = Data_cleaning.run_clean(temp_inf_file, temp_cl_file)
        if not success_clean:
            raise Exception("清洗步骤失败")

        # 步骤 3: BERT 分析
        success_analysis = bert_analysis.run_analysis(temp_cl_file, temp_tr_file)
        if not success_analysis:
            raise Exception("BERT 分析步骤失败")

        # --- 6. 追加数据到主文件 ---
        log(f"步骤 4: 正在将新数据追加到 {main_data_file}...")
        if not os.path.exists(temp_tr_file):
            raise FileNotFoundError("BERT 分析未成功生成 _tr.csv 文件。")

        new_data_df = pd.read_csv(temp_tr_file)

        if new_data_df.empty:
            log("警告：新生成的数据为空，无需追加。")
        else:
            file_exists = os.path.exists(main_data_file)
            new_data_df.to_csv(
                main_data_file,
                mode='a',
                header=not file_exists,
                index=False,
                encoding='utf-8-sig'
            )
            log(f"成功追加 {len(new_data_df)} 条新数据。")

    except Exception as e:
        log(f"管线执行失败: {e}")

    finally:
        # --- 7. 清理临时文件 ---
        log("步骤 5: 正在清理临时文件...")
        try:
            if os.path.exists(temp_inf_file): os.remove(temp_inf_file)
            if os.path.exists(temp_cl_file): os.remove(temp_cl_file)
            if os.path.exists(temp_tr_file): os.remove(temp_tr_file)
            log("清理完成。")
        except Exception as e:
            log(f"清理临时文件时出错: {e}")

    log("所有任务执行完毕。")


# --- 脚本入口 ---
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python pipeline_runner.py <bv_number> <partition>")
        sys.exit(1)

    bv_number_arg = sys.argv[1]
    partition_arg = sys.argv[2]

    run_pipeline(bv_number_arg, partition_arg)