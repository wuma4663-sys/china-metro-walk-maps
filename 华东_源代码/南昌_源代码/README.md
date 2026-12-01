# 南昌市地铁步行 1 公里覆盖图

地图包含南昌全市六区三县的行政边界，并附完整运营线网的放大图。站点按 2026 年 12 月 1 日的运营线网选取，包括 1、2、3、4 号线，换乘站合并后共 113 座。四条线路均在南昌市内，图面在市界外留白。 [南昌轨道交通运营线路](https://www.ncmtr.com/dtxl/2.html) · [南昌市行政区划](https://www.nc.gov.cn/ncszf/jrnc/201912/832f98c00ee54fffb9209388d8c4898e.shtml)

## 复现地图

使用 64 位 Python 3.12。下载 `jiangxi-261130.osm.pbf`，放入 `nanchang/`，与 `extract.py` 同级。程序会核对发布方 MD5。 [下载江西路网快照](https://download.geofabrik.de/asia/china/jiangxi/jiangxi-261130.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/jiangxi/jiangxi-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可用 `python build.py --jiangxi D:/data/jiangxi-261130.osm.pbf`。安装依赖和下载快照后，构建可以离线运行。构建生成 `nanchang/nanchang-walk.svg`，并保留用于复查的中间文件。

## 计算口径

- 深红线标出沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表。步行路线可以跨越行政界线，图面按南昌市界裁切。
- 59 座站使用 OpenStreetMap 中可接入路网的站口。54 座棕色站点使用估算接驳。`nanchang/approaches.json` 记录了这些站对应的 OSM 路段、站区方位及枢纽接驳参数。最短路从已绘道路开始，并从一公里的步行预算中扣除估算的站前接驳距离。机场和铁路枢纽另计站内通道距离。 [1 号线北延及 2 号线东延站区位置](https://zjj.nc.gov.cn/nczfbzglj/fgxw/202105/37f493190c5f40b5aef77eb29c1fcafe.shtml) · [3 号线配套衔接方案](https://ncjt.nc.gov.cn/ncsjtj/gkgsgg/202010/c0e1bbbb67b6455eb988d8a48b4930da/files/42a861633cf44c3cb6bdc22346ac673c.pdf) · [4 号线站口及配套方案](https://www.nc.gov.cn/ncszf/jrnc/202111/8702fd7386324b01841f19812c28d7b0.shtml)
- 步道、出入口和门禁的绘制完整度会影响局部边界。悬停站点可查看名称、所属线路及接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `nanchang/extract.py`、`stations.py` | 提取边界与路网、转换坐标、匹配站点和站口 |
| `route.py`、`nanchang/route_nanchang.py`、`nanchang/approaches.py` | 计算路网接驳和最短步行距离 |
| `coverage.py`、`nanchang/tiles.py` | 生成可达地表范围和步行路段 |
| `nanchang/draw.py`、`nanchang/qa.py` | 绘制 SVG，独立校验最短距离、行政边界与矢量图层 |

运营站点和坐标取自高德线网，路网、行政边界、水域和已绘站口来自 OpenStreetMap 江西快照。GCJ-02 坐标转换后，使用以东经 116° 为中央经线的 WGS 84 横轴墨卡托投影，以米计算步行距离。 [高德南昌线网](https://www.amap.com/ssr/subway/nanchang-3601) · [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 江西](https://download.geofabrik.de/asia/china/jiangxi.html)
