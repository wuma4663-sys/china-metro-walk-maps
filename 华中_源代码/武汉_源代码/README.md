# 武汉市地铁步行 1 公里覆盖图

地图标出武汉全市 13 个市辖区，附中心城区放大图。线网以 2026 年 12 月 1 日为准，纳入地铁 1、2、3、4、5、6、7、8、11、12、16、19 号线和阳逻线。12 号线按 37 站全环绘制，阳逻线包含通往中一路的连接线。换乘站按车站去重，火车枢纽两侧各有独立站名的站点分别计数。[武汉运营线网](https://maps.amap.com/ssr/subway/wuhan-4201) · [12 号线及阳逻线运营公告](https://www.wuhan.gov.cn/hdjl/rdhy/202610/t20261028_2869806.shtml) · [武汉市行政区划](https://www.wuhan.gov.cn/zwgk/xxgk/zcwd/202111/t20211123_1857620.shtml)

图面和覆盖面按武汉市辖区统计，共 296 座运营站。11 号线葛店南站位于鄂州。[鄂州市开通公告](https://gdkfq.ezhou.gov.cn/gk/xxgkml/hygq/202107/t20210720_412666.html)

区界采用法定行政区划口径。按武汉市公开区情，军山、沌口、沌阳三个街道计入蔡甸区。构建时用三处街道的 OSM 边界调整快照中按经开区管理范围绘制的汉南区边界。[蔡甸区区情](https://dfz.wuhan.gov.cn/sqgk/gqqq/202006/t20200622_1383016.shtml) · [经开区与汉南区规划说明](https://www.whkfq.gov.cn/xxgk/zc/qtzdgk/gwhqzf/202201/t20220124_1912899.html)

## 复现地图

使用 64 位 Python 3.12。下载湖北 OpenStreetMap 快照，将 `hubei-261130.osm.pbf` 放入 `wuhan/`。构建程序会核对发布方的 MD5。[下载湖北路网快照](https://download.geofabrik.de/asia/china/hubei/hubei-261130.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/hubei/hubei-261130.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `wuhan/wuhan-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近地铁出入口不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政区界。
- **珊瑚红色块**按 8 米地表网格估算。出入口、人行道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 203 座，采用站前接驳估算。另有 92 座接入了已绘制的站口。`wuhan/approaches.json` 记录对应的 OSM 道路和取点依据。估算接驳采用站位或有资料支持的站区接点。接驳距离按至相应道路的直线距离乘以 1.25，再加 75 米计入 1 公里预算。铁路和机场枢纽以公开出行资料中的公共广场或交通中心作为接驳依据。[汉口站北广场启用公告](https://jtj.wuhan.gov.cn/jtzx/zwdt/202610/t20261029_2870648.shtml) · [天河机场换乘说明](https://jtj.wuhan.gov.cn/jtzx/zwdt/202601/t20260116_2712763.shtml)
- **空心站点**为汉钢站。底图在琴台大道沿线缺少可确认的站口步行衔接，地图保留车站标记。[汉钢站接驳公告](https://jtj.wuhan.gov.cn/kyzx/kydt/202611/t20261102_2872498.shtml)
- 街道口 B 口、青鱼嘴 A 口和岳家嘴 D 口按运营方公告中的临时封闭时段处理。[武汉地铁运营公告](https://weibo.com/2/detail/5368875798495525)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `wuhan/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`wuhan/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`wuhan/route_wuhan.py`、`wuhan/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`wuhan/tiles.py` | 生成覆盖面和可达路段 |
| `wuhan/draw.py`、`wuhan/qa.py` | 绘图与校验 |

路网、水域、区界和原有站口采用 OpenStreetMap 数据。站点坐标从 GCJ-02 转换至 WGS 84 / UTM 50N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 湖北](https://download.geofabrik.de/asia/china/hubei/)
