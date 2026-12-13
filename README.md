# Flight Route Analyzer

Flight Route Analyzer 是用于模拟飞行的 Windows x64 航路规划和分析工具。输入机场代码、机场名称或坐标，编辑航点，即可比较实际规划航程、WGS84 最短航程和原始航程。

- **离线地图**支持 2D 和 3D 视图、国家轮廓和卫星底图。Vulkan 模式提供 GPU 渲染，软件模式可用于兼容性排查。
- **航路对比**显示航段距离、航向、预计用时和绕行影响。更换起降机场时暂停原始航线对比，恢复起降机场后自动恢复比较。
- **航路编辑**支持地图选点、拖动、撤销重做，以及 JSON、CSV、GPX 和 KML 导入导出。

## 安装

前往 [GitHub Releases](https://github.com/MinerTob/FlightRouteAnalyzer/releases)，下载 `FlightRouteAnalyzer-Setup-0.6.2.exe`。运行中文安装向导，选择新目录并点击「安装」，完成后即可启动。

## 从源码构建

仓库包含应用、航路计算、着色器、测试和安装向导源码。Release 的 `FlightRouteAnalyzer-Source-0.6.2.zip` 另含离线数据、Vulkan 头文件和构建资源，可作为完整构建目录。使用 Windows x64 和 Python 3.13，安装 `requirements.txt`，通过项目的 `build.cmd` 构建 C++ DLL 并运行测试，再运行 `package62.cmd` 打包应用。现有构建脚本使用 MSVC 和 Ninja。运行 `build-installer62.cmd` 打包安装向导。

仅供模拟飞行。卫星底图使用 NASA Blue Marble 历史合成影像。机场数据来自 OurAirports，轮廓来自 Natural Earth。详细来源及构建说明见 [技术说明](TECHNICAL.md)。

