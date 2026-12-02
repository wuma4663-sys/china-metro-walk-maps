# 北京市地铁步行 1 公里覆盖图

本项目生成北京市域 SVG，绘制 16 个市辖区的边界，并附中心城区放大图。珊瑚红色块是沿步行路网到最近运营车站出入口不超过 1 公里的地表估算范围，深红线是可达的人行路段。

## 运行

1. 将 `beijing-261130.osm.pbf` 放到 `beijing/`，与 `extract.py` 同级。程序会用 `beijing.md5` 校验文件。 [固定日期快照](https://download.geofabrik.de/asia/china/beijing-261130.osm.pbf) · [Geofabrik 北京](https://download.geofabrik.de/asia/china/beijing.html)
2. 打开本目录的 PowerShell，用 64 位 Python 3.12 安装依赖并执行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

程序生成 `beijing/beijing-walk.svg`。准备好快照和依赖后可离线运行。

## 数据和计算

- 运营线网按 2026 年 12 月 2 日核对。纳入地铁、首都机场线、大兴机场线、西郊线和亦庄 T1 线。换乘站按站名合并。八角游乐园停运施工，22 号线尚未载客开通，市郊铁路使用独立线网。 [高德运营线网](https://maps.amap.com/ssr/subway/beijing-1100) · [北京地铁站点](https://www.bjsubway.com/station/xltcx/) · [亦庄 T1 线](https://www.mtr.bj.cn/service/line/distable/Yizhuang%20T1%20Line.html) · [八角游乐园运营公告](https://bjsubway.com/news/qyxw/yyzd/2025-05-26/129660.html) · [22 号线开通准备](https://www.beijing.gov.cn/fuwu/bmfw/sy/jrts/202608/t20260825_4836108.html)
- 区界、步行路网及水面来自 OpenStreetMap。市界及西城区的完整关系从 OSM 另行取得。地图沿用北京市民政局市域地图的地理范围，绘制市域连片区域和区内飞地。投影为 WGS 84 / UTM 50N。 [市域行政区划](https://mzj.beijing.gov.cn/art/2026/7/16/art_9984_692516.html) · [北京市界关系](https://www.openstreetmap.org/relation/912940) · [西城区关系](https://www.openstreetmap.org/relation/568660) · [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright)
- 站口由 OpenStreetMap 与百度地图公开标注交叉补充。路网按可步行的道路、广场、桥、台阶和通道建图，排除有明确步行限制的路径。`beijing/station-access.json` 记录人工核对的站口与枢纽接驳来源。有轨电车 T1 线的接驳由分方向的站台侧位置估算。用到估算接驳的车站以琥珀色标记，接驳距离计入 1 公里。 [百度地图](https://map.baidu.com/) · [首都机场线乘车指引](https://www.bcia.com.cn/dtjcx.html)
- `beijing/tiles.py` 将已验证的步行路段延伸到 8 米网格，计算时考虑水面、围栏和显式受限地带。图面裁切至北京市界。大兴机场地铁站的站点位置在京冀界外，本次快照未找到能核实的 1 公里内公共步行路径进入北京市域。`beijing/qa.py` 独立核对路网最短距离、绕行样本、图面和区界。站口状态、门禁和步行路网资料的完整度会影响局部结果。
