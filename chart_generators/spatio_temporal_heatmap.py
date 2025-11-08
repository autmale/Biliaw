# chart_generators/spatio_temporal_heatmap.py
import pandas as pd
from pyecharts.charts import HeatMap
from pyecharts import options as opts


def create_spatio_temporal_sentiment_heatmap(df):
    """
    创建时空情感热力矩阵
    展示不同时间段、不同地区的情感倾向分布
    """
    if df.empty:
        heatmap = HeatMap()
        heatmap.set_global_opts(title_opts=opts.TitleOpts(title="时空情感热力图（无数据）"))
        return heatmap

    temp_df = df.copy()

    # 处理时间
    temp_df['时间'] = pd.to_datetime(temp_df['时间'], format='%Y-%m-%d %H:%M:%S 北京时间')
    temp_df['小时'] = temp_df['时间'].dt.hour

    # 情感倾向数值化
    sentiment_map = {'正向': 1, '负向': -1, '中性': 0}
    temp_df['情感数值'] = temp_df['BERT标签'].map(sentiment_map)

    # 按小时和IP属地聚合情感倾向
    heatmap_data = []

    # 获取主要地区
    top_regions = temp_df['IP属地'].value_counts().head(10).index.tolist()

    for hour in range(24):
        for region in top_regions:
            region_hour_data = temp_df[(temp_df['IP属地'] == region) & (temp_df['小时'] == hour)]
            if not region_hour_data.empty:
                avg_sentiment = region_hour_data['情感数值'].mean()
                heatmap_data.append([hour, region, avg_sentiment])

    # 创建热力图
    heatmap = (
        HeatMap(init_opts=opts.InitOpts(width="100%", height="600px"))
        .add_xaxis(list(range(24)))
        .add_yaxis(
            series_name="情感倾向",
            yaxis_data=top_regions,
            value=heatmap_data,
            label_opts=opts.LabelOpts(is_show=True, position="inside"),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="时空情感热力矩阵",
                                      subtitle="24小时×地区的情感倾向分布"),
            xaxis_opts=opts.AxisOpts(
                name="小时",
                type_="category",
                axislabel_opts=opts.LabelOpts(rotate=0)
            ),
            yaxis_opts=opts.AxisOpts(
                name="地区",
                type_="category"
            ),
            visualmap_opts=opts.VisualMapOpts(
                min_=-1,
                max_=1,
                orient="horizontal",
                pos_left="center",
                pos_bottom="10%",
                range_color=["#313695", "#4575b4", "#74add1", "#abd9e9",
                             "#e0f3f8", "#ffffbf", "#fee090", "#fdae61",
                             "#f46d43", "#d73027", "#a50026"]
            ),
            tooltip_opts=opts.TooltipOpts(
                formatter="{b}点 {a}地区: {c}情感值"
            )
        )
    )

    return heatmap