# 济南市地铁步行 1 公里覆盖图

地图标出济南全市 10 个市辖区和 2 个县，附中心城区放大图。运营范围采用 2026 年 12 月 1 日的地铁 1、2、3、4、6 号线东段和 8 号线，共 102 座车站，换乘站只计一次。云巴 1 号线和济阳线属于其他轨道制式。[济南运营线网](https://maps.amap.com/ssr/subway/jinan-3701) · [济南市政府开通公告](https://www.jinan.gov.cn/col/col52/art/2025/art_2cc25d668c1b4e177e63a48d7847df53.html) · [济南市行政区划](https://jnmz.jinan.gov.cn/col/col8407/art/2026/art_2c8454850e5341e9829f9e4c7be11122.html)

## 复现地图

使用 64 位 Python 3.12。下载山东 OpenStreetMap 快照，把 `shandong-261130.osm.pbf` 放进 `jinan/` 目录。构建程序会核对发布方的 MD5。[下载山东路网快照](https://download.geofabrik.de/asia/china/shandong/shandong-261130.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/shandong/shandong-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `jinan/jinan-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近运营地铁站出入口不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政区界。
- **珊瑚红色块**按 8 米地表网格估算。小路、过街通道、出入口和门禁的绘制完整度会影响局部边界。
- **棕色站点**共 56 座，采用站前接驳估算。另有 44 座站使用已接入步行路网的 OSM 站口。`jinan/approaches.json` 记录对应的 OSM 道路和取点依据。估算的接驳距离计入 1 公里预算，站口位置和道路连接仍可能影响局部结果。[济南地铁 4、6、8 号线车站工程图册](https://jnjtj.jinan.gov.cn/col15133/art/2025/art_15133_4784190.html)
- **空心站点**为山大龙山站和公路技师学院站。两座站位于经十东路沿线。快照未绘出可衔接至周边路网的站口步道，地图保留车站标记。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `jinan/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`jinan/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`jinan/route_jinan.py`、`jinan/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`jinan/tiles.py` | 生成覆盖面和可达路段 |
| `jinan/draw.py`、`jinan/qa.py` | 绘图与校验 |

路网、水域、区界和原有站口采用 OpenStreetMap 数据。站点坐标从 GCJ-02 转换至 WGS 84 / UTM 50N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 山东](https://download.geofabrik.de/asia/china/shandong/)
