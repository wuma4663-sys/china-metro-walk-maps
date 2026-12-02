# 沈阳市地铁步行 1 公里覆盖图

本项目生成沈阳全市 SVG，绘制 10 个市辖区、2 个县和 1 个县级市的边界，并附中心城区放大图。珊瑚红色块表示沿步行路网到最近运营地铁站口不超过 1 公里的地表估算，深红线表示满足该距离的步行路段。

## 运行

1. 将 `liaoning-261201.osm.pbf` 放入 `shenyang/`，与 `extract.py` 同级。程序用 `liaoning.md5` 校验快照。 [辽宁快照](https://download.geofabrik.de/asia/china/liaoning-261201.osm.pbf) · [Geofabrik 辽宁](https://download.geofabrik.de/asia/china/liaoning.html)
2. 在本目录打开 PowerShell，使用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

程序生成 `shenyang/shenyang-walk.svg`。准备好快照和依赖后可离线运行。

## 数据和计算

- 按 2026 年 12 月 2 日的运营线网，纳入沈阳地铁 1、2、3、4、9、10 号线。3 号线包含 2026 年 6 月 30 日投入运营的东段。换乘站合并后共 144 座。浑南有轨电车独立运营，本图采用沈阳地铁的运营站点口径。 [沈阳地铁](https://www.symtc.com/) · [高德运营线网](https://maps.amap.com/ssr/subway/shenyang-2101)
- OpenStreetMap 提供道路、人行道、桥、台阶、水面、门禁及区界。站口位置结合 OSM 与百度地图公开标注。投影为 WGS 84 / UTM 51N，以米为单位。 [辽宁省行政区划](https://www.ln.gov.cn/web/sqgk/xzqh/2025101310554615413/index.shtml) · [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright) · [百度地图](https://map.baidu.com/)
- `route.py` 在有向步行路网上计算最短距离。用到估算接驳的车站以琥珀色标记，接驳长度计入 1 公里预算。`shenyang/station-access.json` 保留人工核对过的出入口、接驳与来源。路网、门禁和站口开放状态数据的完整程度会影响局部结果。
- `shenyang/tiles.py` 用 8 米网格估算地表覆盖，并裁切至沈阳市界。`shenyang/qa.py` 独立核对最短路、绕行排除样本、区县界和矢量图面。
