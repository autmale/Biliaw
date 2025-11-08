# chart_generators/radar_chart.py
import pandas as pd
import numpy as np
from pyecharts.charts import Radar
from pyecharts import options as opts


def create_user_behavior_radar(df):
    """
    创建用户行为多维度雷达图
    展示不同分区用户在多个维度的行为特征对比
    """
    print(f"=== 雷达图数据调试信息 ===")
    print(f"原始数据行数: {len(df)}")

    if df.empty:
        print("原始数据为空")
        radar = Radar()
        radar.set_global_opts(title_opts=opts.TitleOpts(title="用户行为雷达图（无数据）"))
        return radar

    # 复制数据，避免修改原数据
    temp_df = df.copy()

    # 处理等级列 - 提取数字部分
    print("处理等级列...")
    temp_df['等级数值'] = temp_df['等级'].str.extract('(\d+)').astype(float)

    # 确保数值列是数值类型
    temp_df['点赞'] = pd.to_numeric(temp_df['点赞'], errors='coerce')
    temp_df['二级评论条数'] = pd.to_numeric(temp_df['二级评论条数'], errors='coerce')

    # 过滤掉非数值数据（只过滤点赞和二级评论条数，等级数值应该都是有效的）
    temp_df = temp_df.dropna(subset=['点赞', '二级评论条数'])

    if temp_df.empty:
        print("过滤后数据为空")
        radar = Radar()
        radar.set_global_opts(title_opts=opts.TitleOpts(title="用户行为雷达图（无有效数据）"))
        return radar

    # 计算每个分区的多维度指标
    metrics_data = []

    # 获取所有分区
    partitions = temp_df['分区'].unique()

    for partition in partitions:
        partition_data = temp_df[temp_df['分区'] == partition]

        # 计算各项指标
        avg_likes = partition_data['点赞'].mean()
        total_likes = partition_data['点赞'].sum()
        avg_secondary_comments = partition_data['二级评论条数'].mean()
        avg_level = partition_data['等级数值'].mean()
        comment_count = len(partition_data)  # 评论数量

        metrics_data.append({
            '分区': partition,
            '平均点赞': avg_likes,
            '总点赞': total_likes,
            '平均二级评论': avg_secondary_comments,
            '平均等级': avg_level,
            '评论数量': comment_count
        })

    # 创建指标数据框
    metrics = pd.DataFrame(metrics_data)

    # 归一化处理（0-100分）
    numeric_cols = ['平均点赞', '总点赞', '平均二级评论', '平均等级', '评论数量']
    normalized_metrics = metrics.copy()

    for col in numeric_cols:
        min_val = metrics[col].min()
        max_val = metrics[col].max()
        if max_val > min_val:  # 避免除以零
            normalized_metrics[col] = (metrics[col] - min_val) / (max_val - min_val) * 100
        else:
            normalized_metrics[col] = 50  # 如果所有值相同，设为中间值

    # 雷达图维度定义
    schema = [
        opts.RadarIndicatorItem(name="点赞影响力", max_=100),
        opts.RadarIndicatorItem(name="互动深度", max_=100),
        opts.RadarIndicatorItem(name="评论活跃度", max_=100),
        opts.RadarIndicatorItem(name="用户成熟度", max_=100),
        opts.RadarIndicatorItem(name="内容传播力", max_=100)
    ]

    radar = (
        Radar(init_opts=opts.InitOpts(width="100%", height="600px"))
        .add_schema(schema=schema)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="用户行为多维度雷达图", subtitle="各分区用户特征对比"),
            legend_opts=opts.LegendOpts(pos_left="center", pos_bottom="10%")
        )
    )

    # 为每个分区添加数据
    colors = ['#c23531', '#2f4554', '#61a0a8', '#d48265', '#91c7ae', '#749f83', '#ca8622']

    for i, row in normalized_metrics.iterrows():
        # 重新组织数据匹配schema顺序
        data = [
            row['平均点赞'],  # 点赞影响力
            row['平均二级评论'],  # 互动深度
            row['评论数量'],  # 评论活跃度
            row['平均等级'],  # 用户成熟度
            row['总点赞']  # 内容传播力
        ]

        radar.add(
            series_name=row['分区'],
            data=[data],
            linestyle_opts=opts.LineStyleOpts(color=colors[i % len(colors)], width=2),
            areastyle_opts=opts.AreaStyleOpts(opacity=0.1),
            # 不显示数据点标签，保持图表整洁
            label_opts=opts.LabelOpts(is_show=False)
        )

    return radar