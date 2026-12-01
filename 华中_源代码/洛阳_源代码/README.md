# 洛阳市地铁步行 1 公里覆盖图

地图标出洛阳全市七区七县的行政边界，并附中心城区运营线网放大图。截至 2026 年 12 月 1 日，1 号线为红山至杨湾，2 号线为二乔路至八里堂。解放路换乘站合并计数，共 33 座运营站。全部运营站均在洛阳市内，图面在市界外留白。 [洛阳轨道交通](https://www.lysubway.com.cn/index.html) · [洛阳市政府行政区划概况](https://www.ly.gov.cn/mlly/)

## 复现地图

使用 64 位 Python 3.12。下载 `henan-261130.osm.pbf`，放入 `luoyang/`，与 `extract.py` 同级。程序会核对发布方 MD5。 [下载河南路网快照](https://download.geofabrik.de/asia/china/henan/henan-261130.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/henan/henan-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可用 `python build.py --henan D:/data/henan-261130.osm.pbf`。安装依赖和下载快照后，构建可以离线运行。程序生成 `luoyang/luoyang-walk.svg`，并保留用于复查的中间文件。

## 计算口径

- 深红线标出沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表。步行路线可以跨越行政界线，图面按洛阳市界裁切。
- 15 座棕色站点使用估算接驳。谷水、秦岭路等 14 座站的已绘出入口与站内通道相连，地面路网接点按同侧的已绘道路补齐。龙门高铁站按北广场和下沉广场的公共通道选取已绘步道。所有估算距离均计入一公里预算。 `luoyang/approaches.json` 记录了出入口编号、接驳路段和枢纽参数。 [洛阳市主城区适老化无障碍交通出行服务指南](https://oss.ly.gov.cn/upload-file/files/20250305/653c4ba6920342b2a23a769d3ab89108.pdf) · [2 号线站点介绍](https://m.thepaper.cn/newsDetail_forward_15688308)
- 步道、出入口和门禁的绘制完整度会影响局部边界。悬停站点可查看站名、所属线路和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `luoyang/extract.py`、`stations.py` | 提取边界与路网、转换坐标、匹配站点和出入口 |
| `route.py`、`luoyang/route_luoyang.py`、`luoyang/approaches.py` | 计算站前接驳和最短步行距离 |
| `coverage.py`、`luoyang/tiles.py` | 生成可达地表范围和步行路段 |
| `luoyang/draw.py`、`luoyang/qa.py` | 绘制 SVG，独立校验最短距离、行政边界与矢量图层 |

运营站点和坐标取自高德线网，路网、行政边界、水域和已绘站口来自 OpenStreetMap 河南快照。GCJ-02 坐标转换后，使用以东经 112.5° 为中央经线的 WGS 84 横轴墨卡托投影，以米计算距离。 [高德洛阳线网](https://www.amap.com/ssr/subway/luoyang-4103) · [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 河南](https://download.geofabrik.de/asia/china/henan.html)
