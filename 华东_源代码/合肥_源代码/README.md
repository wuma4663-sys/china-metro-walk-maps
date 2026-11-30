# 合肥市地铁步行 1 公里覆盖图

本目录是合肥全市版 SVG 的 Python 源码。地图显示 4 个市辖区、4 个县和县级巢湖市的边界，附中心城区放大图。运营范围采用 2026 年 11 月 30 日的线网，包含 1–8 号线和 S1 线合肥段的 204 座运营站。

## 运行

1. 下载 Geofabrik 的 `anhui-261129.osm.pbf`，改名为 `anhui.osm.pbf`，放入 `hefei/`，与 `extract.py` 同级。程序会核对快照大小和 `anhui.md5`。 [原始快照](https://download.geofabrik.de/asia/china/anhui/anhui-261129.osm.pbf) · [Geofabrik 安徽页面](https://download.geofabrik.de/asia/china/anhui.html)
2. 在本目录打开 PowerShell，使用 64 位 Python 3.12 安装依赖并执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

生成的文件是 `hefei/hefei-walk.svg`。安装依赖后可以离线运行。各步骤也会在 `hefei/` 下保存中间结果，方便复查。

## 计算方法与数据

- `hefei/extract.py` 从安徽 OpenStreetMap 快照提取区县界、可步行的道路、桥梁和通道，以及水域、建筑和受限区域。坐标以 WGS84 / UTM 50N 投影到米制平面。 [OpenStreetMap 版权与 ODbL](https://www.openstreetmap.org/copyright) · [合肥市区划编码](https://dbba.sacinfo.org.cn/attachment/downloadStdFile?pk=ec9eaae0ba62842c719eeeb1e5fda2b6a9560d934f917b38e6b986245a27d6c9)
- `hefei/amap.json` 保存运营站点，`hefei/exits.json` 保存补充站口。`stations.py` 合并站口数据，`route.py` 和 `hefei/route_hefei.py` 计算沿路到最近站口的最短步行距离。已知站口和路网间缺失的短接驳按道路与障碍物估算，并计入距离。 [高德地铁线网](https://ditu.amap.com/ssr/subway/hefei-3401) · [百度地图](https://map.baidu.com/) · [S1 线开通范围](https://www.crecg.com/web/xwzx61/gsyw87/2026112316363769083/index.html)
- `hefei/tiles.py` 和 `coverage.py` 用 8 米网格估算道路周边的可达地表，`hefei/draw.py` 绘制 SVG，`hefei/qa.py` 独立复查最短路和图面结构。珊瑚红是地表估算范围，深红是步行路段。站口坐标、门禁和路网漏绘会影响局部结果。
- 203 座站有可用于计算的站口，空心圆标记的新桥 2 号航站楼站缺少可接入模型的公共步行道路。T1 航站楼和综合交通中心之间的接驳巴士不计入步行路网。 [机场接驳说明](https://feng.ifeng.com/c/8xyFW70O1db)
