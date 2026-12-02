# 大连市地铁步行 1 公里覆盖图

地图标出大连 10 个县级行政区的边界，另设中心城区、金州至普兰店和旅顺口放大图。采用 2026 年 12 月 2 日核对的运营线网，包含 1、2、3、5、12、13 号线。3 号线主线和九里支线分列，九里支线与 13 号线贯通运营。按同名站合并后共 100 座，全部位于大连市内，市界外留白。 [高德大连线网](https://amap-pc-ssr.amap.com/ssr/subway/dalian-2102) · [大连交通集团运营公告](https://www.dltransgrp.com/subway/subwayShow.do?newsId=b23f128b60204e4f922094da1a3aad63) · [辽宁省行政区划](https://www.ln.gov.cn/web/sqgk/xzqh/2025101310554615413/index.shtml)

## 复现地图

使用 64 位 Python 3.12。下载 Geofabrik 发布的 `liaoning-261201.osm.pbf`，放入 `dalian/`，与 `extract.py` 同级。程序会核对本项目记录的 SHA-256。 [下载辽宁路网快照](https://download.geofabrik.de/asia/china/liaoning/liaoning-261201.osm.pbf)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他目录时，可用 `python build.py --liaoning D:/data/liaoning-261201.osm.pbf`。安装依赖并取得快照后可离线构建。输出文件为 `dalian/dalian-walk.svg`。

## 计算口径

- 深红线表示沿道路、人行道、桥和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表，沿大连市界和海岸线裁切。
- 98 座车站接入步行路网，其中 57 座的部分或全部站前接驳采用估算，以棕色标出。估算从已绘站口或站点附近接入可步行道路，接驳距离计入一公里预算。长店堡、石河黄旗缺少可核实的步行连接，以空心圆标出。悬停站点可查看站名、运营线路和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `dalian/amap.json` | 运营线路清单、站序和站点坐标 |
| `dalian/extract.py`、`dalian/coastline.py` | 提取行政边界、海岸线和路网 |
| `stations.py`、`route.py`、`dalian/route_dalian.py` | 匹配站口并计算最短步行距离 |
| `dalian/approaches.py`、`dalian/approaches.json` | 估算站前连接并核对沿线障碍 |
| `coverage.py`、`dalian/tiles.py` | 计算可达地表和步行路段 |
| `dalian/draw.py`、`dalian/qa.py` | 绘制 SVG，校验行政边界、海岸线和最短路 |

路网、水域、行政边界、海岸线和已绘站口来自 OpenStreetMap。高德 GCJ-02 坐标转换后，使用中央经线为东经 122° 的 WGS 84 横轴墨卡托投影，以米计算距离。 [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 辽宁数据页](https://download.geofabrik.de/asia/china/liaoning.html)
