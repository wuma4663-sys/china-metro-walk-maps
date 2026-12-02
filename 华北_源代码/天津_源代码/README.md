# 天津市地铁步行 1 公里覆盖图

地图标出天津全市 16 个市辖区的行政边界，右侧放大中心城区和滨海新区。采用 2026 年 12 月 2 日的运营线网，包含地铁 1 至 11 号线、Z4 线及津静线。4 号线南北段分计，共 14 个运营线路或区段，按同名站合并后共 253 座。8 号线包含 2026 年 11 月 28 日开通的区段和与其贯通的原 6 号线二期。所列运营站均位于天津市内，市界外留白。 [高德天津线网](https://detail.amap.com/ssr/subway/tianjin-1200) · [天津政务网 8 号线开通公告](https://www.tj.gov.cn/zmhd/hygqx/202611/t20261126_7663837.html) · [Z4 线北段开通公告](https://www.teda.gov.cn/contents/21/100321.html)

## 复现地图

使用 64 位 Python 3.12。下载 `hebei-261201.osm.pbf`，放入 `tianjin/`，与 `extract.py` 同级。该 Geofabrik 快照包含北京和天津，程序会核对发布方的 MD5。 [下载路网快照](https://download.geofabrik.de/asia/china/hebei/hebei-261201.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/hebei/hebei-261201.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可用 `python build.py --hebei D:/data/hebei-261201.osm.pbf`。安装依赖和下载快照后，构建可以离线运行。程序生成 `tianjin/tianjin-walk.svg`，并保留用于复查的中间文件。

## 计算口径

- 深红线标出沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表，按市界与海岸线裁切。
- 251 座站接入步行路网，其中 141 座的部分或全部站前接驳采用估算，以棕色标出。估算从已绘站口或站点附近接入公开可步行道路，并把接驳距离计入一公里预算。人民医院、于台两站因缺少可核实的连接，以空心圆标出。缺绘的步道和门禁也会影响局部覆盖。悬停站点可查看站名、所属运营线路和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `tianjin/extract.py`、`tianjin/coastline.py` | 提取行政边界、海岸线和路网 |
| `stations.py`、`route.py`、`tianjin/route_tianjin.py` | 匹配站口并计算最短步行距离 |
| `tianjin/approaches.py`、`tianjin/approaches.json` | 复现站前估算连接并校验沿线障碍 |
| `coverage.py`、`tianjin/tiles.py` | 生成可达地表范围和步行路段 |
| `tianjin/draw.py`、`tianjin/qa.py` | 绘制 SVG，校验最短步行距离、行政边界和海岸线裁切 |

运营站点和坐标取自高德线网。路网、水域、行政边界、海岸线和已绘站口来自 OpenStreetMap 快照。GCJ-02 坐标转换后，使用中央经线为东经 117° 的 WGS 84 横轴墨卡托投影，以米计算距离。 [天津政务网行政区划](https://www.tj.gov.cn/sq/tjgk/qhyrk/xzqh/202005/t20200522_2615441.html) · [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 数据页](https://download.geofabrik.de/asia/china/hebei.html)
