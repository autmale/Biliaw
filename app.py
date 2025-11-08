# app.py
import sys
import subprocess
import traceback
import json
from flask import Flask, render_template, request, jsonify, make_response

# (这里没有 'json_encoder' 的 import)

from data_processing.data_loader import load_filtered_data
from chart_generators import map_chart
from chart_generators import Data_visualization as dv
from chart_generators import heatmap_chart
from chart_generators import create_partition_like_ranking  # 添加这行导入
from chart_generators.radar_chart import create_user_behavior_radar
from chart_generators.spatio_temporal_heatmap import create_spatio_temporal_sentiment_heatmap
from chart_generators.sankey_chart import create_user_profile_sankey
from chart_generators.scatter_2d import create_2d_user_behavior_scatter

from pyecharts.charts import Bar, Pie, Map, HeatMap
from pyecharts import options as opts

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get_chart_data', methods=['GET'])
def get_chart_data():
    response = None
    status_code = 200

    try:
        partition = request.args.get('partition', '不分类')
        gender = request.args.get('gender', '不分类')
        level = request.args.get('level', '不分类')
        chart_type = request.args.get('chart_type', 'ip_map')  # 定义 chart_type 变量

        print(f"=== 收到图表请求 ===")
        print(f"图表类型: {chart_type}, 分区: {partition}, 性别: {gender}, 等级: {level}")

        df_for_chart = None
        is_gender_dist_special_case = False

        if chart_type == 'gender_dist':
            df_for_chart = load_filtered_data(partition=partition, level=level, gender='不分类')
            is_gender_dist_special_case = True
        else:
            df_for_chart = load_filtered_data(partition=partition, gender=gender, level=level)

        if df_for_chart.empty:
            print(
                f"警告：在分区 '{partition}', 性别 '{'不分类' if is_gender_dist_special_case else gender}', 等级 '{level}' 条件下找不到数据。")
            # 创建空图表
            empty_chart = Bar().set_global_opts(
                title_opts=opts.TitleOpts(title="暂无数据"),
                xaxis_opts=opts.AxisOpts(name="暂无数据"),
                yaxis_opts=opts.AxisOpts(name="暂无数据")
            )
            response = make_response(empty_chart.dump_options_with_quotes())
        else:
            chart = None
            try:
                if chart_type == 'ip_map':
                    chart = map_chart.create_ip_map(df_for_chart)
                elif chart_type == 'top20_hot':
                    print("开始生成 Top20 热度图表...")
                    chart = dv.create_top20_hot_comments(df_for_chart)
                    print("Top20 热度图表生成成功")
                elif chart_type == 'level_dist':
                    chart = dv.create_level_distribution(df_for_chart)
                elif chart_type == 'sentiment_dist':
                    chart = dv.create_sentiment_distribution(df_for_chart)
                elif chart_type == 'gender_dist':
                    chart = dv.create_gender_pie(df_for_chart)
                elif chart_type == 'level_like_heatmap':
                    chart = heatmap_chart.create_level_like_heatmap(df_for_chart)
                elif chart_type == 'partition_ranking':  # 添加新的图表类型
                    chart = create_partition_like_ranking(df_for_chart)
                elif chart_type == 'user_radar':
                    chart = create_user_behavior_radar(df_for_chart)
                elif chart_type == 'spatio_temporal_heatmap':
                    chart = create_spatio_temporal_sentiment_heatmap(df_for_chart)
                elif chart_type == 'user_sankey':
                    chart = create_user_profile_sankey(df_for_chart)
                elif chart_type == '3d_scatter':
                    chart = create_2d_user_behavior_scatter(df_for_chart)

                if chart:
                    response = make_response(chart.dump_options_with_quotes())
                else:
                    return jsonify({"error": f"图表类型 '{chart_type}' 尚未实现"}), 404

            except Exception as chart_error:
                print(f"生成 {chart_type} 图表时出错: {chart_error}")
                import traceback
                traceback.print_exc()
                return jsonify({
                    "error": f"生成 {chart_type} 图表时出错",
                    "details": str(chart_error),
                    "traceback": traceback.format_exc()
                }), 500

    except Exception as e:
        print(f"获取图表数据时出错: {e}")
        traceback.print_exc()

        error_chart = Bar().set_global_opts(
            title_opts=opts.TitleOpts(title="服务器错误"),
            xaxis_opts=opts.AxisOpts(name="错误"),
            yaxis_opts=opts.AxisOpts(name="详情")
        )
        response = make_response(error_chart.dump_options_with_quotes())
        status_code = 500

    response.mimetype = "application/json"
    return response, status_code


# --- 3. 添加新视频 API ---
# (保持不变)
@app.route('/add_video', methods=['POST'])
def add_video():
    bv_number = request.form.get('bv_number')
    partition = request.form.get('partition')

    if not bv_number or not partition:
        return jsonify({"status": "error", "message": "缺少 BV 号或分区参数"}), 400

    try:
        print(f"收到任务：处理 BV={bv_number}, 分区={partition}")
        return jsonify({"status": "success", "message": "视频处理任务已启动 (模拟)"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# --- 启动服务器 ---
if __name__ == '__main__':
    app.run(debug=True, port=5000)