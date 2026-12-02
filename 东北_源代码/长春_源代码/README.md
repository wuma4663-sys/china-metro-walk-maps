# 长春市地铁步行 1 公里覆盖图

地图标出长春全市 7 个市辖区、1 个县和 3 个县级市，附中心城区放大图。线网以 2026 年 12 月 2 日为准，采用轨道交通 1 至 8 号线，包含同网运营的 3、4、8 号轻轨。各线依次有 15、27、34、21、18、22、19、12 座车站，合并同一换乘站后共 142 座。[长春轨道交通冬季首末班表](https://www.thepaper.cn/newsDetail_forward_34383042) · [高德线网](https://ditu.amap.com/ssr/subway/changchun-2201) · [吉林省行政区划](https://www.jl.gov.cn/shengqing/jlgk/xzqh/wap.html)

5 号线纳入已开放的长影旧址博物馆站。[5 号线开通信息](https://www.crecg.com/zttzjt/xwzx/gsyw/2026100815530326700/index.html) · [长影旧址博物馆站开放实地报道](https://news.sina.com.cn/zx/gj/2026-10-23/doc-iniweqhs8071864.shtml) · [7 号线开通信息](https://jldrc.jl.gov.cn/zdxm/202608/t20260826_3665575.html)

## 复现地图

使用 64 位 Python 3.12。下载吉林 OpenStreetMap 快照，将 `jilin-261201.osm.pbf` 放入 `changchun/`。构建程序会核对发布方的 MD5。[下载吉林路网快照](https://download.geofabrik.de/asia/china/jilin/jilin-261201.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/jilin/jilin-261201.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `changchun/changchun-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近车站不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政边界。
- **珊瑚红色块**按 8 米地表网格估算。站口、步道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 123 座。这些站点的 OSM 站口坐标缺失，采用站位或已绘人行设施附近的接驳估算。其余 19 座使用已接入步行路网的 OSM 站口。`changchun/approaches.json` 记录估算所用的 OSM 道路及个别地面接点。估算的接驳距离包含站内通行预留，并计入 1 公里预算。

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `changchun/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`changchun/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`changchun/route_changchun.py`、`changchun/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`changchun/tiles.py` | 生成覆盖面和可达路段 |
| `changchun/draw.py`、`changchun/qa.py` | 绘图与校验 |

路网、水域、区界和已有站口采用 OpenStreetMap 数据。站位坐标从 GCJ-02 转换至 WGS 84 / UTM 51N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 吉林](https://download.geofabrik.de/asia/china/jilin.html)
