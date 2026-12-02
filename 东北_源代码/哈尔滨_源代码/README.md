# 哈尔滨市地铁步行 1 公里覆盖图

本目录的 Python 源码生成哈尔滨全市 SVG。地图绘制 9 个市辖区、7 个县和 2 个县级市的边界，并放大中心城区。珊瑚红色块表示沿步行路网到最近运营站口不超过 1 公里的地表估算，深红线表示符合距离条件的步行路段。

## 运行

1. 将 `heilongjiang-261201.osm.pbf` 放到 `harbin/`，与 `extract.py` 同级。程序使用 `heilongjiang.md5` 校验文件。 [黑龙江路网快照](https://download.geofabrik.de/asia/china/heilongjiang-261201.osm.pbf) · [Geofabrik 黑龙江](https://download.geofabrik.de/asia/china/heilongjiang.html)
2. 在本目录打开 PowerShell，用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

程序生成 `harbin/harbin-walk.svg`。准备好快照和依赖后可离线运行。

## 数据和计算

- 运营线网按 2026 年 12 月 2 日核对，纳入 1、2、3 号线。镜泊路的重复记录和跨线路换乘站合并后，共 73 座车站。 [哈尔滨地铁线网](https://maps.amap.com/ssr/subway/haerbin-2301) · [3 号线贯通运营](https://www.hlj.gov.cn/hlj/c107858/202411/c00_31788193.shtml)
- 路网、区县界和水面来自 OpenStreetMap。站口结合 OSM 与百度地图公开标注。投影为 WGS 84 / UTM 52N，以米为单位。 [黑龙江省行政区划](https://www.hlj.gov.cn/hlj/c108500/list_left_tt.shtml) · [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright) · [百度地图](https://map.baidu.com/)
- `route.py` 在有向步行路网上计算最短距离。图上用琥珀色标出采用较长站前接驳估算的车站，接驳长度计入 1 公里。`harbin/station-access.json` 保留人工核对的出入口与接驳。门禁、站口开放和步行路网数据的完整度会影响局部结果。
- `harbin/tiles.py` 用 8 米网格估算地表可达范围并裁切至哈尔滨市界。`harbin/qa.py` 独立核对最短路、绕行排除样本、区县界及矢量图面。
