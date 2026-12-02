# 呼和浩特市地铁步行 1 公里覆盖图

地图标出呼和浩特全市 4 个市辖区、4 个县和 1 个旗，附中心城区放大图。线网以 2026 年 12 月 2 日为准。1 号线 20 站，2 号线 24 站，合并换乘站新华广场后共 43 座。[呼和浩特地铁运营时刻表](https://www.hhhtmetro.com/hsdtwap/bmfw_lcskb) · [运营线网](https://maps.amap.com/ssr/subway/huhehaote-1501) · [呼和浩特市九个旗县区](https://zrzyj.huhhot.gov.cn/ztzl/ztzl_50646/yhyshj2024/gzjb/202412/t20241227_1830382.html)

站名采用 2026 年 11 月 26 日起使用的内蒙古大剧院、白塔。白塔国际机场已转场至盛乐国际机场，白塔和白塔西仍按地铁车站统计，覆盖模型采用地面公共路网。[车站更名及机场转场](https://inews.nmgnews.com.cn/system/2026/11/21/030427973.shtml)

## 复现地图

使用 64 位 Python 3.12。下载内蒙古 OpenStreetMap 快照，将 `inner-mongolia-261201.osm.pbf` 放入 `hohhot/`。构建程序会核对发布方的 MD5。[下载内蒙古路网快照](https://download.geofabrik.de/asia/china/inner-mongolia/inner-mongolia-261201.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/inner-mongolia/inner-mongolia-261201.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `hohhot/hohhot-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近地铁出入口不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过旗县区边界。
- **珊瑚红色块**按 8 米地表网格估算。站口、步道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 15 座，采用站前接驳估算。其余 28 座使用已接入步行路网的 OSM 站口。随附的 `hohhot/approaches.json` 记录接驳点及所用的 OSM 道路，估算的接驳距离计入 1 公里预算。部分站点借助已绘站口的位置补接至周边路网。[呼和浩特市地铁 1 号线出入口说明](https://m.thepaper.cn/newsDetail_forward_5440769)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `hohhot/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`hohhot/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`hohhot/route_hohhot.py`、`hohhot/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`hohhot/tiles.py` | 生成覆盖面和可达路段 |
| `hohhot/draw.py`、`hohhot/qa.py` | 绘图与校验 |

路网、水域、区界和原有站口采用 OpenStreetMap 数据。站点坐标从 GCJ-02 转换至 WGS 84 / UTM 49N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 内蒙古](https://download.geofabrik.de/asia/china/inner-mongolia/)
