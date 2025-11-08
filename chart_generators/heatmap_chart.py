import pandas as pd
from pyecharts.charts import HeatMap
from pyecharts import options as opts


def create_level_like_heatmap(df: pd.DataFrame):
    """
    创建等级与点赞关系的热力图。
    X 轴: 等级 (LV1-LV6)
    Y 轴: 点赞数分箱
    值: 评论数量
    """

    # 检查数据
    if df.empty or '等级' not in df.columns or '点赞' not in df.columns:
        print("热力图: 数据为空或缺少'等级'/'点赞'列")
        return HeatMap().set_global_opts(
            title_opts=opts.TitleOpts(title="等级与点赞关系热力图"),
            empty_list_opt=opts.EmptyListOpt(text="暂无数据")
        )

    df_copy = df.copy()

    # 1. 确保'点赞'列是数字类型
    df_copy['点赞'] = pd.to_numeric(df_copy['点赞'], errors='coerce').fillna(0).astype(int)

    # 2. 定义等级和点赞数的"箱" - 使用更密集的分箱
    level_order = [f'LV{i}' for i in range(1, 7)]

    # 更密集的点赞数分箱 - 特别关注低点赞区间
    like_bins = [-1, 0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, float('inf')]
    like_labels = [
        '0', '1', '2', '3-5', '6-10', '11-20', '21-50',
        '51-100', '101-200', '201-500', '501-1k',
        '1k-2k', '2k-5k', '5k-10k', '10k+'
    ]

    # 3. 对数据进行分箱
    df_copy['点赞分箱'] = pd.cut(df_copy['点赞'], bins=like_bins, labels=like_labels, right=True)

    # 4. 聚合数据：按等级和点赞分箱分组计数
    grouped = df_copy.groupby(['等级', '点赞分箱'], observed=False).size().unstack(fill_value=0)

    # 确保行(等级)和列(点赞)都按我们定义的顺序排列
    grouped = grouped.reindex(index=level_order, columns=like_labels, fill_value=0)

    # 5. 准备 Echarts 需要的数据格式
    # 格式为 [x_index, y_index, value]
    value_data = []
    x_axis_data = grouped.index.tolist()  # 等级 (LV1-LV6)
    y_axis_data = grouped.columns.tolist()  # 点赞分箱
    max_val = 0  # 用于视觉映射

    for i, level in enumerate(x_axis_data):
        for j, like_bin in enumerate(y_axis_data):
            count = int(grouped.loc[level, like_bin])
            value_data.append([i, j, count])
            if count > max_val:
                max_val = count

    # 6. 创建 Pyecharts 热力图
    c = (
        HeatMap()
        .add_xaxis(x_axis_data)
        .add_yaxis(
            series_name="评论数",
            yaxis_data=y_axis_data,
            value=value_data,
            label_opts=opts.LabelOpts(is_show=True, position="inside"),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="等级与点赞关系热力图"),
            legend_opts=opts.LegendOpts(is_show=False),
            toolbox_opts=opts.ToolboxOpts(
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            ),
            tooltip_opts=opts.TooltipOpts(
                trigger="item",
                formatter=lambda
                    p: f"等级: {x_axis_data[p.data[0]]}<br/>点赞区间: {y_axis_data[p.data[1]]}<br/>评论数: {p.data[2]}"
            ),
            visualmap_opts=opts.VisualMapOpts(
                min_=0,
                max_=max_val,
                orient="horizontal",
                pos_left="center",
                pos_bottom="10px"
            ),
            yaxis_opts=opts.AxisOpts(
                type_="category",
                name="点赞数区间",
                name_location="middle",
                name_gap=40,
                axislabel_opts=opts.LabelOpts(rotate=45)  # 旋转标签以避免重叠
            ),
            xaxis_opts=opts.AxisOpts(
                type_="category",
                name="用户等级",
                name_location="middle",
                name_gap=30
            )
        )
    )
    return c


# --- (可选) 测试函数 ---
if __name__ == "__main__":
    # 创建一个模拟的 DataFrame 来测试
    import numpy as np

    np.random.seed(0)
    mock_data = {
        '等级': np.random.choice([f'LV{i}' for i in range(1, 7)], size=1000),
        '点赞': np.random.randint(0, 2000, size=1000)
    }
    test_df = pd.DataFrame(mock_data)

    print("--- 正在生成测试热力图 ---")
    heatmap_chart = create_level_like_heatmap(test_df)

    # 生成一个 HTML 文件来查看结果
    heatmap_chart.render("test_heatmap.html")
    print("--- 测试热力图已生成 (test_heatmap.html) ---")