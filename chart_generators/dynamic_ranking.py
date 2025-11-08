# chart_generators/dynamic_ranking.py
import pandas as pd
from pyecharts.charts import Bar, Timeline
from pyecharts import options as opts


def create_partition_like_ranking(df):
    """
    创建分区点赞排名变化图（动态横向柱状图）
    展示七个分区之间的累计点赞数排名随时间变化
    """

    if df.empty:
        bar = Bar()
        bar.set_global_opts(
            title_opts=opts.TitleOpts(title="分区点赞排名变化（无数据）"),
            xaxis_opts=opts.AxisOpts(name="点赞数"),
            yaxis_opts=opts.AxisOpts(name="分区", type="category")
        )
        return bar

    # 复制数据
    temp_df = df.copy()

    # 处理时间列
    try:
        temp_df['时间'] = pd.to_datetime(temp_df['时间'], format='%Y-%m-%d %H:%M:%S 北京时间')
    except Exception as e:
        print(f"时间解析错误: {e}")
        temp_df['时间'] = pd.to_datetime(temp_df['时间'])

    # 提取小时信息
    temp_df['小时'] = temp_df['时间'].dt.hour

    # 已知的七个分区列表
    all_partitions = ['动画', '游戏', '鬼畜', '音乐', '影视', '知识', '科技']

    # 调试信息
    print(f"数据总行数: {len(temp_df)}")
    print(f"小时范围: {temp_df['小时'].min()} - {temp_df['小时'].max()}")
    print(f"分区分布: {temp_df['分区'].value_counts()}")

    # 计算每个分区的累计点赞数（按小时累加）
    cumulative_data = []

    # 为每个小时计算到该小时为止的累计点赞数
    for hour in range(24):
        # 获取从0点到当前小时的所有数据
        hour_data = temp_df[temp_df['小时'] <= hour]

        # 按分区聚合，计算累计点赞数
        cumulative_by_partition = hour_data.groupby('分区')['点赞'].sum().reset_index()

        # 确保所有分区都有数据
        for partition in all_partitions:
            if partition not in cumulative_by_partition['分区'].values:
                cumulative_by_partition = pd.concat([cumulative_by_partition, pd.DataFrame({
                    '分区': [partition],
                    '点赞': [0]
                })], ignore_index=True)

        # 添加小时信息
        cumulative_by_partition['小时'] = hour
        cumulative_data.append(cumulative_by_partition)

    # 合并所有小时的数据
    cumulative_hourly_data = pd.concat(cumulative_data, ignore_index=True)

    # 创建时间轴
    timeline = Timeline(init_opts=opts.InitOpts(width="100%", height="600px"))

    # 为每个小时创建柱状图
    for hour in range(24):
        # 获取该小时的累计数据
        hour_data = cumulative_hourly_data[cumulative_hourly_data['小时'] == hour]

        # 按点赞数排序（降序）
        hour_data = hour_data.sort_values('点赞', ascending=True)

        # 确保分区名称正确
        partitions = hour_data['分区'].tolist()
        likes = hour_data['点赞'].tolist()

        # 创建横向柱状图
        bar = (
            Bar(init_opts=opts.InitOpts(width="100%", height="500px"))
            .add_yaxis(
                series_name="累计点赞数",
                y_axis=likes,  # 点赞数作为Y轴数据
                category_gap="50%",
                label_opts=opts.LabelOpts(
                    position="right",
                    formatter="{c}",
                    color="#333",
                    font_weight="bold",
                    is_show=True
                ),
                itemstyle_opts=opts.ItemStyleOpts(
                    color="#5470c6"
                )
            )
            .add_xaxis(partitions)  # 分区名称作为X轴
            .reversal_axis()  # 反转坐标轴，使柱状图横向显示
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title=f"分区累计点赞排名变化 - {hour:02d}:00",
                    subtitle="按小时展示各分区累计点赞数排名"
                ),
                xaxis_opts=opts.AxisOpts(
                    type_="value",  # X轴是数值轴
                    name="累计点赞数",
                    axislabel_opts=opts.LabelOpts(formatter="{value}")
                ),
                yaxis_opts=opts.AxisOpts(
                    type_="category",  # Y轴是分类轴
                    name="分区",
                    axislabel_opts=opts.LabelOpts(interval=0),
                    axisline_opts=opts.AxisLineOpts(is_show=True),
                    axistick_opts=opts.AxisTickOpts(is_show=True),
                    splitline_opts=opts.SplitLineOpts(is_show=False)
                ),
                legend_opts=opts.LegendOpts(is_show=False),
                tooltip_opts=opts.TooltipOpts(
                    trigger="axis",
                    axis_pointer_type="shadow",
                    formatter="{b}: {c} 累计点赞"
                )
            )
            .set_series_opts(
                label_opts=opts.LabelOpts(
                    position="right",
                    formatter="{c}",
                    color="#333",
                    font_weight="bold",
                    is_show=True
                )
            )
        )

        timeline.add(bar, f"{hour:02d}:00")

    # 设置时间轴
    timeline.add_schema(
        orient="horizontal",
        is_auto_play=True,
        is_loop_play=True,
        play_interval=1500,
        pos_left="10%",
        pos_right="10%",
        pos_bottom="0%",
        width="80%",
        label_opts=opts.LabelOpts(
            is_show=True,
            position="top",
            color="#333"
        )
    )

    return timeline