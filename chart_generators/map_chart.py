# chart_generators/map_chart.py

import pandas as pd
from pyecharts.charts import Map
from pyecharts import options as opts


def create_ip_map(df: pd.DataFrame):
    """
    根据传入的 DataFrame 生成 IP 属地分布地图。
    """

    if df.empty or 'IP属地' not in df.columns:
        return (
            Map()
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="IP 属地分布总览",
                    pos_left="center",
                    pos_top="10px"
                )
            )
        )

    # 统计各地区评论数量
    ip_counts = df['IP属地'].value_counts()

    # 省份名称映射，确保使用 PyEcharts 需要的标准名称
    province_mapping = {
        # 直辖市和特别行政区
        '北京': '北京市', '上海': '上海市', '天津': '天津市', '重庆': '重庆市',
        '香港': '香港', '澳门': '澳门', '台湾': '台湾',

        # 省份（添加"省"后缀）
        '河北': '河北省', '山西': '山西省', '辽宁': '辽宁省', '吉林': '吉林省',
        '黑龙江': '黑龙江省', '江苏': '江苏省', '浙江': '浙江省', '安徽': '安徽省',
        '福建': '福建省', '江西': '江西省', '山东': '山东省', '河南': '河南省',
        '湖北': '湖北省', '湖南': '湖南省', '广东': '广东省', '海南': '海南省',
        '四川': '四川省', '贵州': '贵州省', '云南': '云南省', '陕西': '陕西省',
        '甘肃': '甘肃省', '青海': '青海省',

        # 自治区
        '内蒙古': '内蒙古自治区', '广西': '广西壮族自治区', '西藏': '西藏自治区',
        '宁夏': '宁夏回族自治区', '新疆': '新疆维吾尔自治区'
    }

    # 转换为 PyEcharts 需要的格式: [['省份', 数值], ['省份', 数值], ...]
    data_pair = []
    max_val = 0

    for province, count in ip_counts.items():
        # 确保省份名称是字符串，数值是整数
        if pd.notna(province) and pd.notna(count):
            province_str = str(province).strip()

            # 使用映射表转换为标准省份名称
            standard_province = province_mapping.get(province_str, province_str)

            count_int = int(count)

            data_pair.append([standard_province, count_int])

            if count_int > max_val:
                max_val = count_int

    if not data_pair:
        return (
            Map()
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="IP 属地分布总览",
                    pos_left="center",
                    pos_top="10px"
                )
            )
        )

    # 创建地图
    return (
        Map(init_opts=opts.InitOpts(width="100%", height="100%"))
        .add(
            series_name="评论数",
            data_pair=data_pair,
            maptype="china",
            is_map_symbol_show=False  # 不显示地图标记
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(
                title="IP 属地分布总览",
                pos_left="center",
                pos_top="10px"
            ),
            visualmap_opts=opts.VisualMapOpts(
                min_=0,
                max_=max_val,
                is_piecewise=False,
                range_color=["#E0FFFF", "#00BFFF", "#00008B"],
                pos_left="10%",  # 图例位置调整
                pos_top="20%",   # 图例位置调整
                orient="vertical"  # 垂直方向
            ),
            toolbox_opts=opts.ToolboxOpts(
                is_show=True,
                pos_right="10px",
                pos_top="10px",
                feature={
                    "saveAsImage": {"title": "保存图片"},
                    "restore": {"title": "刷新"},
                    "dataView": {"title": "数据视图", "readOnly": True}
                }
            )
        )
        .set_series_opts(
            label_opts=opts.LabelOpts(
                is_show=False  # 不显示省份标签，避免拥挤
            )
        )
    )