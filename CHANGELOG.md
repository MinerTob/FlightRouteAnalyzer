# 0.6.1
首次组成两点航线或载入完整航线时建立原始快照。编辑中间点不会覆盖原始航线。点击“将当前设为原始航线”可更新基准，支持撤销。起终点坐标与基准不一致时暂停对比并隐藏原始线，恢复两端坐标后重新显示。JSON 仍保留原始快照。额外航程相对最短线，航程变化和时间变化相对原始航线。修复仅有起点时“设为终点”覆盖起点的问题。

# 0.6
二维轮廓采用 C++ 扫描线填充和纬度分区索引。小比例尺复用四级抗锯齿缓存（约 85 MiB），大比例尺按视口绘制矢量。复用航路的墨卡托投影。Qt Quick 直接合成轮廓，省去单独计算着色器的同步回读。卫星和球体保留原渲染路径。

# 0.5

## 离线视图
解压整个目录，运行 Launch.cmd。若显卡不支持 Vulkan，运行 Software.cmd。
地图左上角第一键切换二维和三维，第二键显示可切换到的底图。二维默认国家和地区轮廓，三维默认深蓝地球。两种视图分别记忆卫星图开关。切换底图保留视角、航点和航程。仅供模拟飞行。
NASA Blue Marble Next Generation 全球合成影像（5400 × 2700），来自 https://github.com/matplotlib/basemap/tree/v1.3.9/packages/basemap_data/src/mpl_toolkits/basemap_data 的 bmng.jpg。影像为历史拼图，放大后不能辨认跑道细节。Git blob 22eb7f714db4e9f7a533a044ef0a9129a719d8cc。
轮廓数据来自 Natural Earth 1:50m Admin 0 Countries（公共领域），边界按数据集原样显示。https://github.com/nvkelso/natural-earth-vector/tree/master/50m_cultural 。Git blob 7cc7147404cba043d06b5fdd07e2c2d33924689b。
四种视图均无需 API Key。机场数据独立于底图。

# 0.4

全桌面界面迁移到 Qt Quick，使用 QML 重新实现规划、分析、表格、主题与设置。地图改为离屏计算并由同一个 Qt Quick 窗口显示。新增软件启动模式。原 WebEngine 内嵌 Google Maps 改为在系统浏览器打开航线预览。
