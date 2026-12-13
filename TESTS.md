# 0.6.1 原始航线回归测试
运行 FlightRouteAnalyzer.exe --smoke 及 --smoke --software。测试覆盖编辑中间点、设定原始航线、替换终点后暂停对比、撤销与重做、JSON 保存读取和分别设置起终点。

GraphicsApi.VulkanRhi NVIDIA GeForce RTX 4060 Laptop GPU 1
Endpoint change: [['理论最短', '1,610.8'], ['原始航程', '—'], ['额外航程', '+0.0'], ['增加比例', '0.0%'], ['预计总时间', '4h 17m'], ['直达用时', '4h 17m'], ['候选最短', '4h 17m'], ['原始用时', '—'], ['航程变化', '—'], ['时间变化', '—']]
BASELINE PASS
demo PyQt6.QtCore.QPoint(87, 301)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(389, 87)
theme PyQt6.QtCore.QPoint(1291, 29)
settings PyQt6.QtCore.QPoint(1343, 29)
closeSettings PyQt6.QtCore.QPoint(690, 557)
unit PyQt6.QtCore.QPoint(1343, 88)
PASS 7

GraphicsApi.Software CPU 1
Endpoint change: [['理论最短', '1,610.8'], ['原始航程', '—'], ['额外航程', '+0.0'], ['增加比例', '0.0%'], ['预计总时间', '4h 17m'], ['直达用时', '4h 17m'], ['候选最短', '4h 17m'], ['原始用时', '—'], ['航程变化', '—'], ['时间变化', '—']]
BASELINE PASS
demo PyQt6.QtCore.QPoint(87, 301)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(389, 87)
theme PyQt6.QtCore.QPoint(1291, 29)
settings PyQt6.QtCore.QPoint(1343, 29)
closeSettings PyQt6.QtCore.QPoint(690, 557)
unit PyQt6.QtCore.QPoint(1343, 88)
PASS 7

# 0.6 Windows x64 性能测试
Release 下运行 FlightRouteAnalyzer.exe --smoke --perf --hd 。去掉 --hd 并加 --short 即短测。旧版测试使用同一脚本和 0.5 源码。使用 MPTO DCT ZSAM 航线，按帧驱动相机，按 Qt frameSwapped 信号及地图重绘计数，跳过启动帧。pan 固定缩放平移，zoom 同时改变中心和缩放，detail 为局部平移。窗口及地图尺寸为逻辑像素。结果为程序提交帧率，不代表显示器实际刷新率。未评估长航路编辑、卫星、三维或其他硬件的性能。
CTest 通过 navigation、formats、coverage。Release 两种后端均通过四视图切换与航路状态回归。

## 0.5 短测

NVIDIA GeForce RTX 4060 Laptop GPU 849.0 567.0
pan 25 2.22 fps median/p95 ms 450.57 482.71
zoom 25 2.48 fps median/p95 ms 363.98 866.97
detail 25 10.85 fps median/p95 ms 80.9 140.3

## 0.6 同条件短测

NVIDIA GeForce RTX 4060 Laptop GPU 849.0 567.0 window 1380 850 DPR 1.5
pan 25 108.23 fps median/p95 ms 9.42 10.34 max 10.73
zoom 25 119.21 fps median/p95 ms 8.52 9.83 max 10.11
detail 25 150.06 fps median/p95 ms 6.62 7.73 max 8.38

## 0.6 大窗口

NVIDIA GeForce RTX 4060 Laptop GPU 1178.0 657.0 window 1709 940 DPR 1.5
pan 181 86.09 fps median/p95 ms 11.55 12.83 max 15.76
zoom 181 92.19 fps median/p95 ms 10.63 13.42 max 15.29
detail 181 109.43 fps median/p95 ms 9.03 10.5 max 11.08

## Vulkan

GraphicsApi.VulkanRhi NVIDIA GeForce RTX 4060 Laptop GPU 1
demo PyQt6.QtCore.QPoint(87, 301)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(389, 87)
theme PyQt6.QtCore.QPoint(1291, 29)
settings PyQt6.QtCore.QPoint(1343, 29)
closeSettings PyQt6.QtCore.QPoint(690, 557)
unit PyQt6.QtCore.QPoint(1343, 88)
PASS 11

## Software

GraphicsApi.Software CPU 1
demo PyQt6.QtCore.QPoint(87, 301)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(383, 87)
globe PyQt6.QtCore.QPoint(314, 87)
baseMap PyQt6.QtCore.QPoint(389, 87)
theme PyQt6.QtCore.QPoint(1291, 29)
settings PyQt6.QtCore.QPoint(1343, 29)
closeSettings PyQt6.QtCore.QPoint(690, 557)
unit PyQt6.QtCore.QPoint(1343, 88)
PASS 11

# 0.5 Windows x64
Release EXE --smoke 与 --smoke --software 验证四种视图，断言切换底图前后中心、缩放、航点、选择和距离一致，检测主题、设置和单位切换。未测其他硬件和长期帧率。

## 历史测试
# 0.4 验证记录

正常显示的 Windows 桌面窗口中分别运行打包的 FlightRouteAnalyzer.exe --smoke 以及 FlightRouteAnalyzer.exe --software --smoke。两次退出码均为 0。点击示例、球体切换、主题切换、打开和关闭设置、切换航程单位通过。使用 QQuickView.grabWindow 检查控件与地图同帧显示。默认使用 Vulkan RHI 和 RTX 4060 Laptop GPU，备用模式为 GraphicsApi.Software。隐藏窗口不触发正常布局与绘制，不适合鼠标测试。

源码扩展测试 test4.py --smoke 检查输入 SIN、检索和添加、插点、拖动及连续撤销。CTest 通过 14 项导航数学、6 项格式及数据测试和 48092 座常规机场逐条坐标检索。未实测其他显卡、其他安装环境、Google Maps 在线鉴权。无法根据此次测试唯一确定旧版黑屏原因。新版移除了旧的混合窗口路径。
