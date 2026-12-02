# 太原市地铁步行 1 公里覆盖图

地图标出太原全市 6 个市辖区、3 个县和 1 个县级市，附中心城区放大图。线网以 2026 年 12 月 2 日为准，包含 1、2 号线。1 号线 24 站，2 号线 23 站，合并换乘站大南门后共 46 座。[太原运营线网](https://maps.amap.com/ssr/subway/taiyuan-1401) · [1 号线开通公告](https://www.lvliang.gov.cn/llxxgk/zfxxgk/xxgkml/shggsy/ggjt/202502/t20250226_1934940.html) · [太原行政区划](https://wjw.shanxi.gov.cn/xwzx/sxdt/202204/t20220418_5881855.shtml)

## 复现地图

使用 64 位 Python 3.12。下载山西 OpenStreetMap 快照，将 `shanxi-261201.osm.pbf` 放入 `taiyuan/`。构建程序会核对发布方的 MD5。[下载山西路网快照](https://download.geofabrik.de/asia/china/shanxi/shanxi-261201.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/shanxi/shanxi-261201.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `taiyuan/taiyuan-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近地铁出入口不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过区县边界。
- **珊瑚红色块**按 8 米地表网格估算。站口、步道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 29 座，采用站前接驳估算。其余 17 座使用可接入步行路网的 OSM 站口。随附的 `taiyuan/approaches.json` 记录接驳点及所用的 OSM 道路，估算的接驳距离计入 1 公里预算。[1 号线站口公示资料](https://www.thepaper.cn/newsDetail_forward_28233119) · [2 号线站口公示资料](https://www.thepaper.cn/newsDetail_forward_8134852) · [太原铁路换乘指引](https://m.thepaper.cn/newsDetail_forward_31603683)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `taiyuan/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`taiyuan/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`taiyuan/route_taiyuan.py`、`taiyuan/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`taiyuan/tiles.py` | 生成覆盖面和可达路段 |
| `taiyuan/draw.py`、`taiyuan/qa.py` | 绘图与校验 |

路网、水域、区界和原有站口采用 OpenStreetMap 数据。站点坐标从 GCJ-02 转换至 WGS 84 / UTM 49N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 山西](https://download.geofabrik.de/asia/china/shanxi/)
