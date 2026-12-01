# 青岛市地铁步行 1 公里覆盖图

地图包含青岛全市七个市辖区、三个县级市的边界，并附胶州湾沿岸放大图。站点按 2026 年 12 月 1 日运营线网选取，包括 1、2、3、4、6、8 号线及蓝谷快线、西海岸快线。换乘站合并后共 176 座。已运营站点均在青岛市内，图面在市界外留白。 [青岛市行政区划](https://www.qingdao.gov.cn/yfqd/qdgk/xzqh/202009/t20200903_68.shtml) · [青岛地铁运营服务](https://www.qingdao.gov.cn/ywdt/zwzl/ggqsydwgk/ggjt_208051/qddtyyyxgs/yyfw/202412/t20241218_8713602.shtml) · [8 号线南段开通](https://www.qingdao.gov.cn/ywdt/zwyw/202609/t20260923_10737936.shtml)

## 复现地图

使用 64 位 Python 3.12。下载 `shandong-261130.osm.pbf`，放入 `qingdao/`，与 `extract.py` 同级。程序会核对发布方 MD5。 [下载山东路网快照](https://download.geofabrik.de/asia/china/shandong/shandong-261130.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/shandong/shandong-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可用 `python build.py --shandong D:/data/shandong-261130.osm.pbf`。安装依赖和下载快照后，构建可以离线运行。程序生成 `qingdao/qingdao-walk.svg`，并保留用于复查的中间文件。

## 计算口径

- 深红线标出沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表。地表覆盖按市界和海岸线裁切，实际可步行的桥梁路段保留。
- 117 座站使用 OpenStreetMap 中可接入路网的出入口，58 座棕色站点使用估算接驳。`qingdao/approaches.json` 记录了接驳所用的 OSM 路段、站区方位和机场或铁路枢纽的参数。路网最短路从已绘道路开始，估算接驳距离计入一公里预算。 [蓝谷快线车站及接驳](https://www.qd-metro.com/news/view.php?id=2255) · [西海岸快线接驳说明](https://news.qingdaonews.com/wap/2018-12/21/content_20262570.htm) · [胶东机场站公共换乘区](https://www.qd-metro.com/informationInfo.php?id=4888)
- 古镇口站保留为空心运营站点。快照中缺少可确认的站口至步行路网连接，因此该站没有生成覆盖色块。图中的其他局部边界也受步道、出入口和门禁的绘制完整度影响。悬停站点可查看站名和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `qingdao/extract.py`、`qingdao/coastline.py` | 提取边界、路网与海岸线，重建陆地范围 |
| `stations.py`、`qingdao/common.py` | 匹配站名、站点和出入口，处理坐标 |
| `route.py`、`qingdao/route_qingdao.py`、`qingdao/approaches.py` | 计算站前接驳和最短步行距离 |
| `coverage.py`、`qingdao/tiles.py` | 生成可达地表范围和步行路段 |
| `qingdao/draw.py`、`qingdao/qa.py` | 绘制 SVG，独立校验最短距离、行政边界、海岸线与矢量图层 |

运营站点和坐标取自高德线网，路网、行政边界、水域、海岸线和已绘站口来自 OpenStreetMap 山东快照。GCJ-02 坐标转换后，使用以东经 120° 为中央经线的 WGS 84 横轴墨卡托投影，以米计算距离。 [高德青岛线网](https://www.amap.com/ssr/subway/qingdao-3702) · [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 山东](https://download.geofabrik.de/asia/china/shandong.html)
