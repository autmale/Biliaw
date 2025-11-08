from urllib3.util.retry import Retry
import time
import math
from urllib.parse import urlparse, parse_qs
import requests
import csv
import json
import pytz
import datetime
from fake_useragent import UserAgent
import random
import sys
with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)
    ps = config['ps']
    file_path_1 = config['file_path_1']
    down = config['down']
    up = config['up']
    type = config['type']
    cookies_str = config['cookies_str']
    bili_jct = config['bili_jct']

def crawl_data_and_append(oid, partition, partition_files):
    # 重试次数限制
    MAX_RETRIES = 2
    # 重试间隔（秒）
    RETRY_INTERVAL = 3
    beijing_tz = pytz.timezone('Asia/Shanghai')#时间戳转换为北京时间
    ua=UserAgent()#创立随机请求头
    all_comments = []#构造数据放在一起的容器  总共评论

    with requests.Session() as session:
        retries = Retry(total=3,  # 最大重试次数，好像没有这个函数
                        backoff_factor=0.1,  # 间隔时间会乘以这个数
                        status_forcelist=[500, 502, 503, 504])
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Cookie': cookies_str,
            'csrf': bili_jct,
        }
        url_long = 'https://api.bilibili.com/x/v2/reply/main'
        url_reply = 'https://api.bilibili.com/x/v2/reply/reply'
        data = {
            'next': str(1),
            'type': type,
            'oid': oid,
            'ps': ps,
            'mode': '3'
        }
        response = session.get(url_long, params=data, headers=headers)
        if response.status_code == 200:
            json_data = response.json()
            if 'data' in json_data:
                if 'top_replies' in json_data['data'] and json_data['data']['top_replies'] not in (None, []):
                    top_replies = json_data['data']['top_replies']
                    print(f"本次爬取含有置顶评论")
                    # print(response.url)
                    for reply in top_replies:
                        name = reply['member']['uname']
                        sex = reply['member']['sex']
                        ctime = reply['ctime']
                        dt_object = datetime.datetime.fromtimestamp(ctime, datetime.timezone.utc)
                        formatted_time = dt_object.strftime('%Y-%m-%d %H:%M:%S') + ' 北京时间'
                        like = reply['like']
                        message = reply['content']['message'].replace('\n', ',')
                        location = reply['reply_control'].get('location', '未知')
                        location = location.replace('IP属地：', '') if location else location
                        current_level = reply['member']['level_info']['current_level']
                        rpid = str(reply['rpid'])
                        count = reply['rcount']
                        all_comments.append([sex, formatted_time, like, message, location, count, current_level])
                        with open(file_path_1, mode='a', newline='', encoding='utf-8-sig') as file:
                            writer = csv.writer(file)
                            writer.writerows(all_comments)
                        all_comments.clear()
                        if count != 0:
                            print(f"在置顶评论中, 该条回复下面总共含有{count}个二级评论")
                            total_pages = math.ceil(float(count) / float(ps)) if count > 0 else 0
                            for page_pn in range(1, total_pages + 1):
                                data_2 = {
                                    'type': type,
                                    'oid': oid,
                                    'ps': ps,
                                    'pn': str(page_pn),
                                    'root': rpid
                                }
                                response = session.get(url_reply, params=data_2, headers=headers)
                                if response.status_code == 200:
                                    print(f"请求置顶评论状态码：200")
                                    json_data = response.json()
                                    if 'data' in json_data and 'replies' in json_data['data']:
                                        # (response.url)
                                        if not json_data['data']['replies']:
                                            print(f"该页replies为空，没有评论")
                                            continue
                                    else:
                                        print(f"不含有内容")
                                else:
                                    print(f"请求错误")
                else:
                    print(f"该{oid}不含有置顶评论")

        for page in range(down, up + 1):
            for retry in range(MAX_RETRIES):
                try:
                    data = {
                        'next': str(page),
                        'type': type,
                        'oid': oid,
                        'ps': ps,
                        'mode': '3'
                    }
                    response = session.get(url_long, params=data, headers=headers)
                    if response.status_code == 200:
                        json_data = response.json()
                        if 'data' in json_data:
                            if 'replies' in json_data['data'] and json_data['data']['replies']:
                                #print(response.url)
                                for comment in json_data['data']['replies']:
                                    count = comment['rcount']
                                    sex = comment['member']['sex']
                                    ctime = comment['ctime']
                                    dt_object = datetime.datetime.fromtimestamp(ctime, datetime.timezone.utc)
                                    formatted_time = dt_object.strftime('%Y-%m-%d %H:%M:%S') + ' 北京时间'
                                    like = comment['like']
                                    message = comment['content']['message'].replace('\n', ',')
                                    location = comment['reply_control'].get('location', '未知')
                                    location = location.replace('IP属地：', '') if location else location
                                    current_level = comment['member']['level_info']['current_level']
                                    all_comments.append([sex, formatted_time, like, message, location,count,current_level])

                                    filename = partition_files.get(partition)
                                    with open(filename, mode='a', newline='', encoding='utf-8-sig') as file:
                                        writer = csv.writer(file,
                                                            quoting=csv.QUOTE_MINIMAL,  # 仅在必要时添加引号
                                                            escapechar='\\',  # 设置转义字符
                                                            delimiter=',')  # 明确指定分隔符
                                        cleaned_data = []
                                        for row in all_comments:
                                            cleaned_row = []
                                            for field in row:
                                                if field is None:
                                                    cleaned_field = ""
                                                else:
                                                    # 替换可能引起问题的字符
                                                    cleaned_field = str(field).replace('\n', ' ').replace('\r', ' ')
                                                cleaned_row.append(cleaned_field)
                                            cleaned_data.append(cleaned_row)
                                        writer.writerows(all_comments)
                                    all_comments.clear()
                                print(f"已经成功爬取第{page}页。")
                            else:
                                print(f"1.在页面 {page} 的JSON响应中缺少 'replies' 键。跳过此页。")
                                break
                        else:
                            print(f"2.在页面 {page} 的JSON响应中缺少 'data' 键。跳过此页。")
                    else:
                        print(f"1.获取页面 {page} 失败。状态码: {response.status_code}")

                    time.sleep(random.uniform(2, 3))
                    break
                except requests.exceptions.RequestException as e:
                    print(f"连接失败: {e}")
                    if retry < MAX_RETRIES - 1:
                        print(f"正在重试（剩余尝试次数：{MAX_RETRIES - retry - 1}）...")
                        time.sleep(RETRY_INTERVAL)
                    else:
                        raise


if __name__ == "__main__":
    # 从CSV文件中读取BV号
    bv_numbers_to_crawl = []
    partition_files = {}  # 存储分区对应的文件对象

    # 读取video_info.csv文件获取BV号和分区信息
    try:
        with open('video_info.csv', 'r', encoding='utf-8-sig') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                bv_number = row['BV号']
                partition_name = row['分区名称']
                bv_numbers_to_crawl.append((bv_number, partition_name))

        print(f"从CSV文件中读取到 {len(bv_numbers_to_crawl)} 个BV号")

    except FileNotFoundError:
        print("错误：video_info.csv文件不存在")
        exit()
    except Exception as e:
        print(f"读取CSV文件时发生错误: {e}")
        exit()

    import os

    # 为每个分区创建对应的CSV文件
    unique_partitions = set(partition for _, partition in bv_numbers_to_crawl)

    # 确保comments目录存在
    os.makedirs("comments", exist_ok=True)

    for partition in unique_partitions:
        filename = f"D:/Ducuments/Code/Python/Programs/Biliaw/data/{partition}_comments.csv"

        # 检查文件是否已存在
        if not os.path.exists(filename):
            # 文件不存在，创建新文件并写入表头
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['性别', '时间', '点赞', '评论', 'IP属地', '二级评论条数', '等级'])
            print(f"为分区 '{partition}' 创建新文件: {filename}")
        else:
            # 文件已存在，直接使用
            print(f"分区 '{partition}' 的文件已存在: {filename}")

        partition_files[partition] = filename

    # 处理每个BV号
    for bv_number, partition in bv_numbers_to_crawl:
        print(f"\n开始处理视频: {bv_number} (分区: {partition})")

        # 调用爬取函数（这里需要修改crawl_data_and_append函数以支持分区参数）
        success = crawl_data_and_append(bv_number, partition, partition_files)

        print("-" * 30)
        time.sleep(random.uniform(3, 15))