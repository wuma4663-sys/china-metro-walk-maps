# 长沙市地铁步行 1 公里覆盖图

地图标出长沙全市六区、一县、两个县级市的边界，并附长沙线网和 3 号线湘潭段的放大图。运营范围取 2026 年 12 月 1 日的 1 至 6 号线与磁浮 S2 线，按同名站合并，共 151 座。其中 148 座在长沙市内，湘潭北站、船形山和黄家湾 3 座在湘潭市。图面绘制长沙全市与这三座站周边，其他市外区域留白。 [高德长沙运营线网](https://www.amap.com/ssr/subway/changsha-4301) · [西环线湘潭段](https://jtt.hunan.gov.cn/jtt/xxgk/gzdt/szdt1/202306/t20230630_29388955.html) · [长沙地铁 2 号线西延开通](https://www.hunan.gov.cn/hnszf/hnyw/zwdt/202609/t20260905_34057435.html)

## 复现地图

使用 64 位 Python 3.12。下载 `hunan-261130.osm.pbf`，放入 `changsha/`，与 `extract.py` 同级。程序会核对发布方 MD5。 [下载湖南路网快照](https://download.geofabrik.de/asia/china/hunan/hunan-261130.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/hunan/hunan-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可用 `python build.py --hunan D:/data/hunan-261130.osm.pbf`。安装依赖和下载快照后，构建可以离线运行。程序生成 `changsha/changsha-walk.svg`，并保留用于复查的中间文件。

## 计算口径

- 深红线标出沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表。
- 路网可跨越行政区界。湘潭站区以三座站的 1.65 公里邻域与湘潭市界相交得到，只用于限定底图和覆盖图层的显示区域。
- 42 座站的站口或站区到地面路网的接驳采用估算，以棕色标记。来源包括已绘站口、站点附近的公开道路，以及长沙南站、湘潭北站和黄花机场公共通道。估算距离计入一公里预算。`changsha/approaches.json` 记录了用到的站口编号、OSM 路段和枢纽参数。 [长沙火车南站公共换乘布局](https://jtt.hunan.gov.cn/xxgk/gzdt/jtyw1/201508/t20150803_3753713.html) · [长沙地铁 6 号线站区走向](https://jtt.hunan.gov.cn/jtt/xxgk/gzdt/szdt1/201706/t20170620_4285928.html)
- 缺绘的步道、出入口和门禁会影响局部覆盖。悬停站点可查看站名、所属线路和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `changsha/extract.py`、`changsha/common.py` | 提取行政界线和路网，计算跨市显示范围 |
| `stations.py`、`route.py`、`changsha/approaches.py` | 匹配站口、估算路网接驳并计算最短步行距离 |
| `coverage.py`、`changsha/tiles.py` | 生成可达地表范围和步行路段 |
| `changsha/draw.py`、`changsha/qa.py` | 绘制 SVG，校验最短步行距离、行政边界和跨市图层 |

运营坐标取自高德线网。路网、水域、行政边界和已绘站口来自 OpenStreetMap 湖南快照。GCJ-02 坐标转换后，使用中央经线为东经 113° 的 WGS 84 横轴墨卡托投影，以米计算距离。 [湖南省统计局行政区划](https://tjj.hunan.gov.cn/hntj/tjsj/hnsq/xzqh/index.html) · [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 湖南](https://download.geofabrik.de/asia/china/hunan.html)
