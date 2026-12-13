# Flight Route Analyzer 0.6.1 · Windows x64

首次组成两点航线或载入完整航线时建立原始快照。编辑中间点不会覆盖原始航线。点击“将当前设为原始航线”可更新基准，支持撤销。起终点坐标与基准不一致时暂停对比并隐藏原始线，恢复两端坐标后重新显示。JSON 仍保留原始快照。额外航程相对最短线，航程变化和时间变化相对原始航线。修复仅有起点时“设为终点”覆盖起点的问题。

二维轮廓采用 C++ 扫描线填充和纬度分区索引。小比例尺复用四级抗锯齿缓存（约 85 MiB），大比例尺按视口绘制矢量。复用航路的墨卡托投影。Qt Quick 直接合成轮廓，省去单独计算着色器的同步回读。卫星和球体保留原渲染路径。

## 离线视图
解压整个目录，运行 Launch.cmd。若显卡不支持 Vulkan，运行 Software.cmd。
地图左上角第一键切换二维和三维，第二键显示可切换到的底图。二维默认国家和地区轮廓，三维默认深蓝地球。两种视图分别记忆卫星图开关。切换底图保留视角、航点和航程。仅供模拟飞行。
NASA Blue Marble Next Generation 全球合成影像（5400 × 2700），来自 https://github.com/matplotlib/basemap/tree/v1.3.9/packages/basemap_data/src/mpl_toolkits/basemap_data 的 bmng.jpg。影像为历史拼图，放大后不能辨认跑道细节。Git blob 22eb7f714db4e9f7a533a044ef0a9129a719d8cc。
轮廓数据来自 Natural Earth 1:50m Admin 0 Countries（公共领域），边界按数据集原样显示。https://github.com/nvkelso/natural-earth-vector/tree/master/50m_cultural 。Git blob 7cc7147404cba043d06b5fdd07e2c2d33924689b。
四种视图均无需 API Key。机场数据独立于底图。


完整解压到新目录。双击 Launch.cmd 或 FlightRouteAnalyzer.exe。请保留同级 _internal 目录。原有航线文件、SQLite 用户库及 DPAPI 密钥可继续使用。主题和飞行参数改存于 %LOCALAPPDATA%\FlightRouteAnalyzer\quick.ini，首次运行需重新设置。仅用于模拟飞行。

## 界面和图形

本版使用 Qt 6.10 Quick / QML，默认 Vulkan RHI。C++23 quickmap.dll 用 Vulkan 计算着色器生成地图并合成航路覆盖层，结果经主机内存交给 Qt Quick 和其他控件统一显示。软件不再嵌入 WebEngine 或另一个地图子窗口。若出现黑屏、驱动不支持或启动异常，请关闭程序后双击 Software.cmd。此模式不用 Vulkan，地球的城市点阵精度较低。

## 使用

左侧输入 ICAO、IATA、OurAirports 标识、名称，或者十进制纬度,经度。回车可载入唯一代码或单坐标，名称和重名需点搜索结果。首两点为起点和终点，此后默认插在终点前。点击“示例”可载入巴拿马 MPTO 至厦门 ZSAM。文本框接受 WSSS RJTT KJFK、DCT 和坐标对。最多 1000 点。

地图滚轮缩放，拖空白处平移或旋转，点击加点，拖动标记改航点。左上角切换球体与平面。“全航线”重置视图，球体背面的点需旋转查看。平面在纬度约 ±85.05° 截断。点击表格行选中航点，左侧选择插入或替换，行末可排序和删除。Ctrl+Z/Y 撤销重做。拖动面板分隔线可调大小。左栏和右栏可上下滚动。

Ctrl+O 打开文件，Ctrl+S 导出。JSON 保留原始和当前航线。CSV 列为 name,lat,lon。GPX、KML 和 TXT 用于交换当前航路，KML 和 TXT 重新导入只保留坐标。航路编号、SID、STAR 不解析。

设置提供本地 CSV 导入、主动联网补充机场和密钥管理。Google Maps 为外部预览，需要自己的 Maps JavaScript API 密钥。点击预览会在系统浏览器打开一次性本机页面，显示当时航线和选中图层。需联网且密钥允许该来源。密钥独立加密保存，使用时会提供给本机预览页面及 Google。预览不能回写航点。未验证联网鉴权。

## 分析口径

WGS84 椭球测地线采用 GeographicLib 2.1。球面大圆和恒向线用半径 6371008.8 m。额外航程相对当前两端的最短测地线。偏离为到有限直达线的近似最小距离。跳过可省按两段之和减直接相连距离计算，多点不能简单相加。跳过需手动确认。固定地速非零时优先使用，否则按真空速和手动均匀风估算。高度以 (R+h)/R 调整巡航时间，滑行、爬升和下降作为附加时间。无实时气象，候选最短仅比较相同两端的原始、当前和直达方案。

## 数据与构建

OurAirports 公共领域数据 https://ourairports.com/data/ 。快照 Git blob 981f0b23a500b050dfb10762c9bc12f41beedf17，内置常规机场 48092 座，其他场地计入后共 72772 条。覆盖范围只针对本快照。仅部分机场含中文别名。离线背景为 GeoNames CC BY 4.0 城市点阵，经 reverse_geocoder 数据投影和栅格化，https://www.geonames.org/ 和 https://creativecommons.org/licenses/by/4.0/ 。非街道或卫星地图。

Source 内使用 x64 MSVC、CMake、Ninja、Python 3.13。安装 requirements.txt 后运行 build.cmd 及 package61.cmd，输出 Release61/FlightRouteAnalyzer。预编译 shader 和地图数据已附。更改 Vulkan API 或着色器后运行 python vkbuild.py，需要 glslangValidator。Qt 绑定采用 PyQt6，程序并非纯 C++。Khronos Vulkan-Headers v1.2.198 许可见 vkh。PyQt6 使用 GPL 版本，对外再分发前请核对第三方许可与完整源代码义务。
