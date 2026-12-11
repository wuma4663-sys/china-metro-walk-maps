# 南宁市地铁步行 1 公里覆盖图

地图标出南宁 7 个市辖区、4 个县和 1 个县级市的行政边界，右侧放大中心城区。采用 2026 年 12 月 11 日核对的南宁地铁 1 至 5 号线，按同名换乘站合并后共 95 座，包含 4 号线的清平坡、龙岗两站。所列运营站均在南宁市内，市界外留白。 [高德南宁线网](https://amap-pc-ssr.amap.com/ssr/subway/nanning-4501) · [广西日报 4 号线后通段](https://ssw.gxrb.com.cn/newspaper/epaper/gxrb/2026-02-08/004/gxrb20260208004.pdf) · [广西行政区划](https://byte.gxnews.com.cn/www.gxzf.gov.cn/mlgxi/gxrw/qhrk/t1003588.shtml)

## 复现地图

使用 64 位 Python 3.12。下载 `guangxi-261210.osm.pbf`，放入 `nanning/`，与 `extract.py` 同级。构建会核对 Geofabrik 发布的 MD5。 [下载广西路网快照](https://download.geofabrik.de/asia/china/guangxi/guangxi-261210.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/guangxi/guangxi-261210.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他目录时，可用 `python build.py --guangxi D:/data/guangxi-261210.osm.pbf`。安装依赖并取得快照后可离线构建。程序生成 `nanning/nanning-walk.svg`。

## 计算口径

- 深红线表示沿道路、人行道、桥梁和通道到最近车站出入口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表，沿南宁市界裁切。
- 95 座站均接入路网，其中 52 座的部分或全部站前接驳采用估算，以棕色标出。估算距离计入一公里预算。秀厢站 A 口到同侧生活道路的中间步道缺绘，按估算距离接驳。悬停站点可查看站名、线路和接驳提示。缺绘的站口、步道和门禁会影响局部结果。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `nanning/amap.json` | 运营线路与站点坐标 |
| `nanning/extract.py`、`nanning/common.py` | 提取行政边界、路网及地理要素 |
| `stations.py`、`route.py`、`nanning/route_nanning.py` | 匹配站口并计算最短步行距离 |
| `nanning/approaches.py`、`nanning/approaches.json` | 复现站前估算连接并核对障碍 |
| `coverage.py`、`nanning/tiles.py` | 计算可达地表和步行路段 |
| `nanning/draw.py`、`nanning/qa.py` | 绘制 SVG，校验最短步行距离和行政边界 |

路网、水域、行政区界和已绘站口来自 OpenStreetMap。高德 GCJ-02 坐标转换后，使用中央经线为东经 108.3° 的 WGS 84 横轴墨卡托投影，以米计算距离。 [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 广西数据页](https://download.geofabrik.de/asia/china/guangxi/)
