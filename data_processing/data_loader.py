import pandas as pd
import os
import glob

# 数据文件存放的目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')


def load_all_data():
    """
    加载 data/ 目录下所有 _comments_tr.csv 文件并合并为一个 DataFrame。
    """
    search_path = os.path.join(DATA_DIR, "*_comments_tr.csv")
    csv_files = glob.glob(search_path)

    if not csv_files:
        print(f"警告：在 {DATA_DIR} 中找不到任何 *_comments_tr.csv 文件。")
        print(f"搜索路径: {search_path}")
        print(f"该目录下的文件: {os.listdir(DATA_DIR)}")
        return pd.DataFrame()

    df_list = []
    for file in csv_files:
        try:
            df = pd.read_csv(file)
            # 从文件名提取分区名称
            file_name = os.path.basename(file)
            partition_name = file_name.replace("_comments_tr.csv", "")
            df['分区'] = partition_name
            df_list.append(df)
            print(f"成功加载分区: {partition_name}, 数据行数: {len(df)}")
        except Exception as e:
            print(f"错误：读取文件 {file} 失败: {e}")

    if not df_list:
        return pd.DataFrame()

    combined_df = pd.concat(df_list, ignore_index=True)
    print(f"总共合并 {len(combined_df)} 条数据，来自 {len(df_list)} 个分区")
    return combined_df


def load_partition_data(partition):
    """
    加载指定分区的 CSV 文件。
    """
    file_name = f"{partition}_comments_tr.csv"
    file_path = os.path.join(DATA_DIR, file_name)

    if not os.path.exists(file_path):
        print(f"警告：找不到文件 {file_path}")
        print(f"可用的文件: {[f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)
        df['分区'] = partition
        print(f"成功加载分区 {partition}，数据行数: {len(df)}")
        return df
    except Exception as e:
        print(f"错误：读取文件 {file_path} 失败: {e}")
        return pd.DataFrame()


def load_filtered_data(partition='不分类', gender='不分类', level='不分类'):
    """
    核心函数：根据所有过滤条件加载并筛选数据。
    """
    print(f"=== 数据过滤参数 ===")
    print(f"分区: {partition}, 性别: {gender}, 等级: {level}")

    if partition == '不分类':
        df = load_all_data()
    else:
        df = load_partition_data(partition)

    if df.empty:
        print("数据为空，停止过滤。")
        return df

    filtered_df = df.copy()
    initial_count = len(filtered_df)
    print(f"初始数据行数: {initial_count}")

    # 首先确保等级列是字符串格式 'LVX'
    if '等级' in filtered_df.columns:
        # 将等级列转换为字符串格式
        filtered_df['等级'] = 'LV' + filtered_df['等级'].astype(str)

    # --- 根据"性别"筛选数据 ---
    if gender != '不分类' and '性别' in filtered_df.columns:
        before_count = len(filtered_df)
        filtered_df = filtered_df[filtered_df['性别'] == gender]
        after_count = len(filtered_df)
        print(f"性别过滤: {before_count} -> {after_count} 行")

    # --- 根据"等级"筛选数据 ---
    if level != '不分类' and '等级' in filtered_df.columns:
        before_count = len(filtered_df)
        # 直接使用字符串比较
        filtered_df = filtered_df[filtered_df['等级'] == level]
        after_count = len(filtered_df)
        print(f"等级过滤: {before_count} -> {after_count} 行")

    print(f"最终数据行数: {len(filtered_df)}")

    # 如果有数据，显示一些基本信息
    if not filtered_df.empty:
        if 'IP属地' in filtered_df.columns:
            print(f"IP属地统计: {filtered_df['IP属地'].value_counts().head()}")
        if '分区' in filtered_df.columns:
            print(f"分区分布: {filtered_df['分区'].value_counts()}")
        # 添加等级信息调试
        if '等级' in filtered_df.columns:
            print(f"等级分布: {filtered_df['等级'].value_counts()}")

    return filtered_df


# --- (可选) 测试函数 ---
if __name__ == "__main__":
    print(f"数据目录位于: {DATA_DIR}")
    print(f"目录内容: {os.listdir(DATA_DIR)}")

    # 测试1：加载所有数据
    print("\n--- 测试1：加载所有数据 ---")
    all_df = load_filtered_data()
    print(f"总共加载 {len(all_df)} 条数据")
    if not all_df.empty:
        print(f"所有列名: {all_df.columns.tolist()}")
        print(f"分区分布: {all_df['分区'].value_counts()}")

    # 测试2：加载特定分区
    print("\n--- 测试2：加载 '游戏' 分区 ---")
    game_df = load_filtered_data(partition='游戏')
    print(f"游戏分区数据行数: {len(game_df)}")

    # 测试3：加载 '动画' 分区, '男' 性别
    print("\n--- 测试3：加载 '动画' 分区, '男' 性别 ---")
    anime_male_df = load_filtered_data(partition='动画', gender='男')
    print(f"动画分区男性数据行数: {len(anime_male_df)}")

    # 测试4：加载 'LV6' 等级
    print("\n--- 测试4：加载 'LV6' 等级 ---")
    lv6_df = load_filtered_data(level='LV6')
    print(f"LV6 等级数据行数: {len(lv6_df)}")