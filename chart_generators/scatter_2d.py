# chart_generators/scatter_2d.py
import pandas as pd
import numpy as np
from pyecharts.charts import Scatter
from pyecharts import options as opts


def create_2d_user_behavior_scatter(df):
    """
    创建用户行为2D散点图
    展示点赞数、评论数和等级的关系
    """
    if df.empty:
        scatter = Scatter()
        scatter.set_global_opts(title_opts=opts.TitleOpts(title="用户行为散点图（无数据）"))
        return scatter

    temp_df = df.copy()

    # 情感倾向数值化
    sentiment_map = {'正向': 2, '负向': 0, '中性': 1}
    temp_df['情感数值'] = temp_df['BERT标签'].map(sentiment_map)

    # 等级数值化 - 提取数字部分并确保是整数
    temp_df['等级数值'] = temp_df['等级'].str.extract('(\d+)').astype(int)

    # 确保数值列是数值类型
    temp_df['点赞'] = pd.to_numeric(temp_df['点赞'], errors='coerce')
    temp_df['二级评论条数'] = pd.to_numeric(temp_df['二级评论条数'], errors='coerce')

    # 过滤掉非数值数据
    temp_df = temp_df.dropna(subset=['点赞', '二级评论条数', '等级数值', '情感数值'])

    if temp_df.empty:
        scatter = Scatter()
        scatter.set_global_opts(title_opts=opts.TitleOpts(title="用户行为散点图（无有效数据）"))
        return scatter

    # 增加散点数到1500个
    sample_size = min(70000, len(temp_df))
    temp_df = temp_df.sample(sample_size, random_state=42)

    # 数据标准化
    temp_df['点赞标准化'] = np.log1p(temp_df['点赞'])
    temp_df['二级评论标准化'] = np.log1p(temp_df['二级评论条数'])

    print(f"2D散点图数据点数: {len(temp_df)}")
    print(f"标准化后点赞范围: {temp_df['点赞标准化'].min():.2f} ~ {temp_df['点赞标准化'].max():.2f}")
    print(f"标准化后二级评论范围: {temp_df['二级评论标准化'].min():.2f} ~ {temp_df['二级评论标准化'].max():.2f}")
    print(f"等级范围: {temp_df['等级数值'].min()} ~ {temp_df['等级数值'].max()}")

    # 创建散点图
    scatter = Scatter(init_opts=opts.InitOpts(width="100%", height="600px"))

    # 添加一个空的x轴（这是必需的）
    scatter.add_xaxis(xaxis_data=[])

    # 为每个等级添加一个系列
    colors = ['#c23531', '#2f4554', '#61a0a8', '#d48265', '#91c7ae', '#749f83']

    for level in range(1, 7):
        level_data = temp_df[temp_df['等级数值'] == level]
        if not level_data.empty:
            # 准备数据点 - 正确的格式: [[x1, y1], [x2, y2], ...]
            data_points = []
            for _, row in level_data.iterrows():
                data_points.append([row['点赞标准化'], row['二级评论标准化']])

            scatter.add_yaxis(
                series_name=f"LV{level}",
                y_axis=data_points,
                symbol_size=8,  # 稍微减小点大小以适应更多数据点
                label_opts=opts.LabelOpts(is_show=False),
                itemstyle_opts=opts.ItemStyleOpts(
                    color=colors[level - 1]  # 使用对应等级的颜色
                )
            )

            print(f"为等级 LV{level} 添加了 {len(data_points)} 个数据点")

    # 设置全局选项
    scatter.set_global_opts(
        title_opts=opts.TitleOpts(
            title="用户行为多维散点图",
            subtitle="展示点赞数、二级评论数和用户等级的关系"
        ),
        xaxis_opts=opts.AxisOpts(
            name="点赞数(对数)",
            type_="value",
            splitline_opts=opts.SplitLineOpts(is_show=True)
        ),
        yaxis_opts=opts.AxisOpts(
            name="二级评论数(对数)",
            type_="value",
            splitline_opts=opts.SplitLineOpts(is_show=True)
        ),
        tooltip_opts=opts.TooltipOpts(
            trigger="item",
            formatter="{a} <br/>点赞: {c[0]:.2f}, 评论: {c[1]:.2f}"
        ),
        legend_opts=opts.LegendOpts(
            pos_left="center",
            pos_bottom="bottom"
        ),
        # 添加数据缩放功能，方便查看密集区域
        datazoom_opts=[
            opts.DataZoomOpts(
                type_="inside",
                xaxis_index=[0],
                range_start=0,
                range_end=100
            ),
            opts.DataZoomOpts(
                type_="inside",
                yaxis_index=[0],
                range_start=0,
                range_end=100
            )
        ]
    )

    return scatter