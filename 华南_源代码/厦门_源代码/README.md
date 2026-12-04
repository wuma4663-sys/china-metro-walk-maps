# 厦门市地铁步行 1 公里覆盖图

地图标出厦门 6 个市辖区的行政边界，另有环湾线网和 6 号线漳州角美段放大图。按 2026 年 12 月 4 日核对的载客线网，纳入 1、2、3、4、6 号线，按同名站合并后共 92 座。4、6 号线纳入已开放载客试乘的区段，3 号线东端截至蔡厝。 [高德厦门线网](https://amap-pc-ssr.amap.com/ssr/subway/xiamen-3502) · [福建省政府跨市线路报道](https://www.fj.gov.cn/zwgk/ztzl/sxzygwzxsgzx/zx/202609/t20260917_7214541.htm) · [厦门市财政局行政区划资料](https://cz.xm.gov.cn/zwxx/czsj/dfzxx/202412/W020241223546337033305.pdf)

厦门市外只绘制漳州市角江路、角美中心、文圃路、角海路、角美东五座站的周边。图中浅绿色背景是站点周边底图，其范围由站点周边 1,650 米与漳州市界求交得出。其余市外区域留白。

## 复现地图

使用 64 位 Python 3.12。下载 `fujian-261203.osm.pbf`，放入 `xiamen/`，与 `extract.py` 同级。程序会核对 Geofabrik 发布的 MD5。 [下载福建路网快照](https://download.geofabrik.de/asia/china/fujian/fujian-261203.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/fujian/fujian-261203.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他目录时，可用 `python build.py --fujian D:/data/fujian-261203.osm.pbf`。安装依赖并取得快照后可离线构建。程序生成 `xiamen/xiamen-walk.svg`。

## 计算口径

- 深红线表示沿道路、人行道、桥梁和通道到最近站口的最短步行距离不超过 1,000 米的路段。珊瑚色表示按 8 米网格估算的可达地表，沿两市显示范围和海岸线裁切。
- 91 座站接入步行路网，其中 40 座的部分或全部站前接驳采用估算，以棕色标出。接驳距离计入一公里预算。丙洲站缺少可核实的步行连接，以空心圆标出。站口、步道和门禁数据的缺漏会影响局部结果。悬停站点可查看站名、线路和接驳提示。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `xiamen/amap.json` | 载客线路清单、站序和站点坐标 |
| `xiamen/extract.py`、`xiamen/coastline.py`、`xiamen/common.py` | 获取行政边界、海岸线和跨市范围 |
| `xiamen/boundary-overrides.geojson` | 补齐省级快照中未闭合的厦门市、翔安区和漳州市边界 |
| `stations.py`、`route.py`、`xiamen/route_xiamen.py` | 匹配站口并计算最短步行距离 |
| `xiamen/approaches.py`、`xiamen/approaches.json` | 复现站前估算连接并核对沿线障碍 |
| `coverage.py`、`xiamen/tiles.py` | 计算可达地表和步行路段 |
| `xiamen/draw.py`、`xiamen/qa.py` | 绘制 SVG，校验最短步行距离、区界和跨市裁切 |

路网、水域、行政边界、海岸线和已绘站口来自 OpenStreetMap。厦门市、翔安区和漳州市的完整边界取自 2026 年 12 月 4 日读取的 OpenStreetMap 关系。高德 GCJ-02 坐标转换后，使用中央经线为东经 118° 的 WGS 84 横轴墨卡托投影，以米计算距离。 [OpenStreetMap 版权和 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 福建数据页](https://download.geofabrik.de/asia/china/fujian.html) · [厦门市](https://www.openstreetmap.org/relation/3242930) · [翔安区](https://www.openstreetmap.org/relation/3243087) · [漳州市](https://www.openstreetmap.org/relation/3242122)
