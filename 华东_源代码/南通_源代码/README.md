# 南通市地铁步行 1 公里覆盖图

地图标出南通全市 3 个市辖区、1 个县和 3 个县级市，附中心城区放大图。站点采用 2026 年 12 月 1 日的运营线网，包含 1、2 号线共 43 座车站，换乘站只计一次。[南通地铁运营服务](https://service.ntrailway.com/) · [南通运营线网](https://maps.amap.com/ssr/subway/nantong-3206) · [南通市行政区划](https://www.nantong.gov.cn/ntsrmzf/xzqh2018/content/4be31396-5fd5-4d30-b8a4-ccef611a5051.html)

## 复现地图

使用 64 位 Python 3.12。下载江苏 OpenStreetMap 快照，把 `jiangsu-261129.osm.pbf` 放进 `nantong/` 目录。构建程序会核对发布方的 MD5。[下载江苏路网快照](https://download.geofabrik.de/asia/china/jiangsu/jiangsu-261129.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/jiangsu/jiangsu-261129.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `nantong/nantong-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近运营地铁站出入口不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政区界。
- **珊瑚红色块**按 8 米地表网格估算。小路、过街通道、出入口和门禁的绘制完整度会影响局部边界。
- **棕色站点**采用站前接驳估算。附带的 `nantong/approaches.json` 记录接驳方向与对应的 OSM 道路，估算的接驳距离计入 1 公里预算。[1 号线工程资料](https://www.ntrailway.com/upload/1/cms/content/editor/1699319666639.pdf) · [2 号线工程资料](https://www.ntrailway.com/upload/1/cms/content/editor/1708592803459.pdf) · [南通火车站北广场换乘说明](https://www.ntrailway.com/html/ntrt/default/xinwenzhongxin/gongsidongtai/2115282736473268226.html)
- 已排除运营方公告临时关闭的崇州大道站 5 号口和图书馆站 6 号口。[崇州大道站公告](https://www.ntrailway.com/html/ntrt/default/xinwenzhongxin/tongzhigonggao/2124792131762610178.html) · [图书馆站公告](https://www.ntrailway.com/html/ntrt/default/xinwenzhongxin/tongzhigonggao/2097233270507921409.html)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `nantong/extract.py`、`nantong/coastline.py` | 提取路网、水域、区界和站口，读取区域陆地底图 |
| `stations.py`、`nantong/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`nantong/route_nantong.py`、`nantong/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`nantong/tiles.py` | 生成覆盖面和可达路段 |
| `nantong/draw.py`、`nantong/qa.py` | 绘图与校验 |

路网、内河、区界和原有站口采用 OpenStreetMap 数据。长江口及黄海的区域陆地底图使用 Natural Earth 1:10m Land 5.1.1 的裁切数据 `nantong/regional-land.geojson`，仅用于绘图。站点坐标从 GCJ-02 转换至 WGS 84 / UTM 51N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 江苏](https://download.geofabrik.de/asia/china/jiangsu/) · [Natural Earth 陆地数据](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/)
