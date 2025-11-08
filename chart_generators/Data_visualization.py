import pandas as pd
from pyecharts.charts import Bar, Pie
from pyecharts import options as opts
import json


def create_top20_hot_comments(df: pd.DataFrame):
    """
    创建评论热度 Top 20 的条形图 (水平)
    """
    if df.empty or '评论' not in df.columns or '点赞' not in df.columns:
        print("热度 Top 20: 数据为空或缺少'评论'/'点赞'列")
        return Bar().set_global_opts(title_opts=opts.TitleOpts(title="评论热度 Top 20"),
                                     empty_list_opt=opts.EmptyListOpt(text="暂无数据"))

    # 确保'点赞'列是数字类型
    df_copy = df.copy()
    df_copy['点赞'] = pd.to_numeric(df_copy['点赞'], errors='coerce').fillna(0)

    # 排序并获取 Top 20
    top20 = df_copy.sort_values(by='点赞', ascending=False).head(20)

    # 为防止评论过长，截断评论
    top20['评论_short'] = top20['评论'].apply(
        lambda x: str(x)[:20] + '...' if len(str(x)) > 20 else str(x)
    )

    # 数据需要反转才能让 pyecharts 正确显示 (从上到下为 1-20)
    top20 = top20.iloc[::-1]

    # 准备工具提示数据
    full_comments = top20['评论'].tolist()

    c = (
        Bar()
        .add_xaxis(top20['评论_short'].tolist())
        .add_yaxis("点赞数", top20['点赞'].astype(int).tolist())
        .reversal_axis()  # 翻转 X/Y 轴，变为水平条形图
        .set_series_opts(label_opts=opts.LabelOpts(position="right"))
        .set_global_opts(
            title_opts=opts.TitleOpts(title="评论热度 Top 20"),
            tooltip_opts=opts.TooltipOpts(
                trigger="axis",
                axis_pointer_type="shadow",
                formatter="""
                function(params) {
                    var index = params[0].dataIndex;
                    var fullComments = %s;
                    return '点赞: ' + params[0].value + '<br/>评论: ' + fullComments[index];
                }
                """ % json.dumps(full_comments, ensure_ascii=False)
            ),
            datazoom_opts=[opts.DataZoomOpts(type_="inside", orient="vertical"),
                           opts.DataZoomOpts(type_="slider", orient="vertical")],
            toolbox_opts=opts.ToolboxOpts(
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            ),
        )
    )
    return c


def create_level_distribution(df: pd.DataFrame):
    """
    创建用户等级分布的饼图
    """
    if df.empty or '等级' not in df.columns:
        print("等级分布: 数据为空或缺少'等级'列")
        return Pie().set_global_opts(title_opts=opts.TitleOpts(title="用户等级分布"),
                                     empty_list_opt=opts.EmptyListOpt(text="暂无数据"))

    # 详细的调试信息
    print(f"=== 等级分布饼图调试信息 ===")
    print(f"数据行数: {len(df)}")
    print(f"等级列数据类型: {df['等级'].dtype}")
    print(f"等级列前10个值: {df['等级'].head(10).tolist()}")

    # 手动创建等级分布数据，不使用 pandas 的 value_counts
    level_order = [f'LV{i}' for i in range(1, 7)]
    level_counts = {level: 0 for level in level_order}

    # 手动计数
    for level_val in df['等级']:
        level_str = str(level_val)
        if level_str in level_counts:
            level_counts[level_str] += 1

    print(f"手动计算的等级分布: {level_counts}")

    # 准备饼图数据
    data_pair = [[level, count] for level, count in level_counts.items()]

    print(f"饼图数据对: {data_pair}")

    c = (
        Pie()
        .add(
            series_name="等级",
            data_pair=data_pair,
            radius=["40%", "70%"],  # 设置为环形图
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="用户等级分布"),
            legend_opts=opts.LegendOpts(orient="vertical", pos_top="15%", pos_left="2%"),
            toolbox_opts=opts.ToolboxOpts(
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            ),
            tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{a} <br/>{b}: {c} ({d}%)"),
        )
        .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)"))
    )
    return c


def create_gender_pie(df: pd.DataFrame):
    """
    创建用户性别分布的饼图
    """
    # 添加详细的调试信息
    print(f"=== 性别分布饼图调试信息 ===")
    print(f"数据行数: {len(df)}")
    print(f"数据列: {df.columns.tolist()}")

    if df.empty or '性别' not in df.columns:
        print("性别分布: 数据为空或缺少'性别'列")
        return Pie().set_global_opts(title_opts=opts.TitleOpts(title="用户性别分布"),
                                     empty_list_opt=opts.EmptyListOpt(text="暂无数据"))

    # 调试性别数据
    print(f"性别列数据类型: {df['性别'].dtype}")
    print(f"性别列唯一值: {df['性别'].unique()}")
    print(f"性别列值计数: {df['性别'].value_counts()}")

    # 确保性别数据是字符串类型
    df_copy = df.copy()
    df_copy['性别'] = df_copy['性别'].astype(str)

    # 手动计算性别分布，避免 pandas 问题
    gender_counts = {}
    for gender_val in df_copy['性别']:
        gender_str = str(gender_val).strip()
        if gender_str not in gender_counts:
            gender_counts[gender_str] = 0
        gender_counts[gender_str] += 1

    print(f"手动计算的性别分布: {gender_counts}")

    # 定义固定的性别顺序和颜色映射
    gender_order = ['男', '女', '保密', '未知']  # 按此顺序排列
    color_map = {
        '男': '#5470c6',  # 蓝色
        '女': '#ff6b81',  # 粉色
        '保密': '#91cc75',  # 绿色
        '未知': '#999999'  # 灰色
    }

    # 按照固定顺序准备饼图数据
    data_pair = []
    colors = []
    for gender in gender_order:
        if gender in gender_counts and gender_counts[gender] > 0:
            data_pair.append([gender, gender_counts[gender]])
            colors.append(color_map.get(gender, '#999999'))

    # 添加其他未在预设顺序中的性别（如果有）
    for gender, count in gender_counts.items():
        if gender not in gender_order and count > 0:
            data_pair.append([gender, count])
            colors.append('#999999')  # 默认灰色

    print(f"排序后的性别饼图数据对: {data_pair}")

    c = (
        Pie()
        .add(
            series_name="性别",
            data_pair=data_pair,
            radius=["40%", "70%"],  # 设置为环形图
            # 设置每个扇区的颜色
            color=colors
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="用户性别分布"),
            legend_opts=opts.LegendOpts(orient="vertical", pos_top="15%", pos_left="2%"),
            toolbox_opts=opts.ToolboxOpts(
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            ),
            tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{a} <br/>{b}: {c} ({d}%)"),
        )
        .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)"))
        # 全局设置颜色
        .set_colors(colors)
    )
    return c


def create_sentiment_distribution(df: pd.DataFrame):
    """
    创建情感倾向分析的堆叠/分组柱状图
    """
    if df.empty or '性别' not in df.columns or 'BERT标签' not in df.columns:
        print("情感分析: 数据为空或缺少'性别'/'BERT标签'列")
        return Bar().set_global_opts(title_opts=opts.TitleOpts(title="情感倾向分析"),
                                     empty_list_opt=opts.EmptyListOpt(text="暂无数据"))

    # 按性别和标签进行分组计数
    grouped = df.groupby(['性别', 'BERT标签']).size().unstack(fill_value=0)

    genders = grouped.index.tolist()
    tags = grouped.columns.tolist()  # e.g., ['中性', '积极']

    c = (
        Bar()
        .add_xaxis(genders)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="情感倾向分析"),
            tooltip_opts=opts.TooltipOpts(trigger="axis", axis_pointer_type="shadow"),
            toolbox_opts=opts.ToolboxOpts(
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            ),
            legend_opts=opts.LegendOpts(pos_left="center"),
        )
    )

    # 为每一种情感标签添加一个 Y 轴系列 (分组显示)
    for tag in tags:
        c.add_yaxis(tag, grouped[tag].tolist())

    return c