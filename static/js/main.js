// 确保在整个 HTML 页面加载完成后才执行脚本
document.addEventListener('DOMContentLoaded', function () {

    // --- 1. 初始化 Echarts 实例 ---
    const chartDom = document.getElementById('chart-container');
    if (!chartDom) {
        console.error("错误：找不到 ID 为 'chart-container' 的 DOM 元素。");
        return;
    }
    const myChart = echarts.init(chartDom);
    // 让图表在窗口大小改变时自动调整
    window.addEventListener('resize', function () {
        myChart.resize();
    });

    // --- 2. 获取所有互动元素的 DOM ---
    // 过滤器
    const partitionSelect = document.getElementById('partition-filter');
    const genderSelect = document.getElementById('gender-filter');
    const levelSelect = document.getElementById('level-filter');

    // 导航栏链接 (只选择侧边栏中的 .nav-link)
    const navLinks = document.querySelectorAll('#sidebarMenu .nav-link');

    // 导入视频表单
    const bvForm = document.getElementById('bv-form');
    const bvInput = document.getElementById('bv-number'); // 获取 BV 号输入框
    const partitionImportSelect = document.getElementById('partition-select-import'); // 获取分区选择框
    const formFeedback = document.getElementById('form-feedback');

    // --- 3. 状态变量 ---
    // 存储当前应显示的图表类型，默认为 'ip_map'
    let currentChartType = 'ip_map';

    // --- 4. 核心函数：更新图表 ---
    function updateChart() {
        console.log(`请求图表: ${currentChartType}`);

        // 显示加载动画
        myChart.showLoading();

        // 获取当前所有过滤器的值
        const partition = partitionSelect.value;
        const gender = genderSelect.value;
        const level = levelSelect.value;

        // 构建 API 请求 URL
        // 使用 URLSearchParams 来安全地构建查询字符串
        const params = new URLSearchParams({
            chart_type: currentChartType,
            partition: partition,
            gender: gender,
            level: level
        });
        const url = `/get_chart_data?${params.toString()}`;

        // 发送 Fetch (AJAX) 请求
        fetch(url)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP 错误！状态: ${response.status}`);
                }
                return response.json();
            })
            .then(options => {
                // 隐藏加载动画
                myChart.hideLoading();

                // 检查后端是否返回了有效的 Echarts options
                if (options && typeof options === 'object' && !options.error) {
                    // 设置 Echarts 选项
                    // 'true' 参数表示清除旧的图表配置
                    myChart.setOption(options, true);
                } else if (options && options.error) {
                    // 后端返回了已知错误
                    console.warn("后端返回错误:", options.error);
                    myChart.showLoading({
                        text: `加载图表失败: ${options.error}`,
                        showSpinner: false
                    });
                } else {
                    // 后端返回了空数据或无效数据
                    console.warn("从后端收到了空的或无效的图表数据:", options);
                    myChart.showLoading({
                        text: '暂无数据或数据格式错误',
                        showSpinner: false
                    });
                }
            })
            .catch(error => {
                // 处理网络错误或 JSON 解析错误
                console.error("获取图表数据时发生错误:", error);
                myChart.hideLoading();
                myChart.showLoading({
                    text: `错误: ${error.message}`,
                    showSpinner: false
                });
            });
    }

    // --- 5. 绑定事件监听 ---

    // A. 监听导航栏链接点击
    navLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault(); // 阻止 <a> 标签的默认跳转行为

            // 获取点击链接的 data-chart-type 属性值
            const chartType = this.getAttribute('data-chart-type');
            if (chartType === currentChartType) {
                return; // 如果点击的是当前图表，则不执行任何操作
            }
            currentChartType = chartType;

            // 更新导航栏的 'active' 状态
            navLinks.forEach(nav => nav.classList.remove('active'));
            this.classList.add('active');

            // 检查是否为“用户性别分布”
            // 根据你的需求，该图表不应进行性别分类
            if (currentChartType === 'gender_dist') {
                genderSelect.disabled = true; // 禁用性别过滤器
                genderSelect.value = '不分类'; // 重置为“不分类”
            } else {
                genderSelect.disabled = false; // 启用性别过滤器
            }

            // 触发图表更新
            updateChart();
        });
    });

    // B. 监听三个过滤器下拉菜单的变更
    partitionSelect.addEventListener('change', updateChart);
    genderSelect.addEventListener('change', updateChart);
    levelSelect.addEventListener('change', updateChart);

    // C. 监听导入视频表单的提交
    bvForm.addEventListener('submit', function(e) {
        e.preventDefault(); // 阻止表单的默认提交（页面刷新）

        // 显示处理中消息
        formFeedback.textContent = '任务提交中，请稍候...';
        formFeedback.className = 'form-text small mt-2 text-info';

        // 获
        // 构造 FormData
        const formData = new FormData();
        formData.append('bv_number', bvInput.value);
        formData.append('partition', partitionImportSelect.value);

        // 发送 POST 请求到 /add_video
        fetch('/add_video', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            // 根据后端返回的状态显示消息
            if (data.status === 'success') {
                formFeedback.textContent = data.message;
                formFeedback.className = 'form-text small mt-2 text-success';

                // 清空表单
                bvForm.reset();

                // (可选) 几秒后自动刷新当前图表，以包含新数据
                setTimeout(() => {
                    formFeedback.textContent = '正在刷新图表...';
                    updateChart(); // 刷新图表
                }, 3000); // 3 秒后刷新

            } else {
                formFeedback.textContent = `错误: ${data.message}`;
                formFeedback.className = 'form-text small mt-2 text-danger';
            }
        })
        .catch(error => {
            console.error('提交表单时发生错误:', error);
            formFeedback.textContent = `提交失败: ${error.message}`;
            formFeedback.className = 'form-text small mt-2 text-danger';
        });
    });


    // --- 6. 页面首次加载 ---
    // 立即加载一次默认图表 (IP 属地总览)
    updateChart();

});