# chart_generators/sankey_chart.py
import pandas as pd
from pyecharts.charts import Sankey
from pyecharts import options as opts


def create_user_profile_sankey(df):
    """
    创建用户画像桑基图
    展示用户属性之间的流动关系
    """
    if df.empty:
        sankey = Sankey()
        sankey.set_global_opts(title_opts=opts.TitleOpts(title="用户画像桑基图（无数据）"))
        return sankey

    temp_df = df.copy()

    # 数据预处理
    temp_df['等级'] = 'LV' + temp_df['等级'].astype(str)

    # 定义节点
    nodes = []

    # 分区节点
    partitions = temp_df['分区'].unique().tolist()
    for partition in partitions:
        nodes.append({"name": f"分区_{partition}"})

    # 性别节点
    genders = temp_df['性别'].unique().tolist()
    for gender in genders:
        nodes.append({"name": f"性别_{gender}"})

    # 等级节点
    levels = temp_df['等级'].unique().tolist()
    for level in levels:
        nodes.append({"name": f"等级_{level}"})

    # 情感节点
    sentiments = temp_df['BERT标签'].unique().tolist()
    for sentiment in sentiments:
        nodes.append({"name": f"情感_{sentiment}"})

    # 构建链接数据
    links = []

    # 分区 -> 性别
    partition_gender = temp_df.groupby(['分区', '性别']).size().reset_index(name='count')
    for _, row in partition_gender.iterrows():
        links.append({
            "source": f"分区_{row['分区']}",
            "target": f"性别_{row['性别']}",
            "value": row['count']
        })

    # 性别 -> 等级
    gender_level = temp_df.groupby(['性别', '等级']).size().reset_index(name='count')
    for _, row in gender_level.iterrows():
        links.append({
            "source": f"性别_{row['性别']}",
            "target": f"等级_{row['等级']}",
            "value": row['count']
        })

    # 等级 -> 情感
    level_sentiment = temp_df.groupby(['等级', 'BERT标签']).size().reset_index(name='count')
    for _, row in level_sentiment.iterrows():
        links.append({
            "source": f"等级_{row['等级']}",
            "target": f"情感_{row['BERT标签']}",
            "value": row['count']
        })

    sankey = (
        Sankey(init_opts=opts.InitOpts(width="100%", height="700px"))
        .add(
            series_name="用户画像流向",
            nodes=nodes,
            links=links,
            pos_top="10%",
            pos_bottom="10%",
            focus_node_adjacency=True,
            linestyle_opt=opts.LineStyleOpts(opacity=0.3, curve=0.5),
            label_opts=opts.LabelOpts(position="right"),
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="用户画像属性流向桑基图"),
            tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{b}")
        )
    )

    return sankey