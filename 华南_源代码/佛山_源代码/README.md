# 佛山市地铁步行 1 公里覆盖图

地图标出佛山全市 5 个市辖区，附中心城区放大图。线网以 2026 年 12 月 11 日的常态运营为准，纳入广佛线、佛山地铁 2、3 号线和广州地铁 7 号线。四条线路在佛山分别有 15、16、37、7 个站，换乘站合并后共 70 座。覆盖模型以佛山市域内的地铁车站为起点。[佛山运营线路概况](https://online.foshanplus.com/FS_PLUS/1080356.html?alias=home) · [高德线网](https://amap-pc-ssr.amap.com/ssr/subway/foshan-4406) · [佛山市行政区划](https://fs-hitech.foshan.gov.cn/attachment/0/504/504021/6266679.pdf#page=94)

3 号线纳入已启用的敦厚站与佛山站。广佛线采用运营方公布的站名“𧒽岗”。[3 号线贯通运营](https://epaper.nfnews.com/nfdaily/html/202606/23/content_10173671.html) · [佛山站启用公告](https://www.foshannews.net/fsxwfb/index/pic/202608/t20260805_6425763.html) · [佛山地铁𧒽岗站](https://www.fmetro.net/xlyy/ckfw/zdxq/gx/content_3539)

## 复现地图

使用 64 位 Python 3.12。随源码附带本图用到的 OpenStreetMap 路网、站口、水域与区界，来自北京时间 2026 年 12 月 4 日的 Geofabrik 广东快照。压缩输入文件 `foshan/osm-input-261203.json.gz` 采用 ODbL 许可。[Geofabrik 广东](https://download.geofabrik.de/asia/china/guangdong.html) · [OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖安装后，构建读取随附输入并可离线运行。程序会生成并校验 `foshan/foshan-walk.svg`。

已有原始 Geofabrik 快照时，可将 `guangdong-261203.osm.pbf` 放入 `foshan/`，执行 `build.py --from-pbf` 从原始数据重新提取，程序会核对随附的 MD5。

## 读图与精度

- **深红线**标出沿步行路网到最近车站不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政边界。
- **珊瑚红色块**按 8 米地表网格估算。站口、步道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 6 座，为湖涌、伦教、广教、叠滘、佛山西站和林岳东。随附的 `foshan/approaches.json` 记录用于估算的 OSM 步行道路与取点依据，估算距离计入 1 公里预算。东平站按当前开放出入口计算。[3 号线出入口指南](https://fs.bendibao.com/ditie/exit_735.shtml) · [湖涌站天桥接驳](https://www.thepaper.cn/newsDetail_forward_23743440)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `foshan/extract.py`、`foshan/snapshot.py` | 从原始快照提取要素，或读取随附数据 |
| `stations.py`、`foshan/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`foshan/route_foshan.py`、`foshan/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`foshan/tiles.py` | 生成覆盖面和可达路段 |
| `foshan/draw.py`、`foshan/qa.py` | 绘图与校验 |

路网、水域、区界和已有站口采用 OpenStreetMap 数据。站位坐标从 GCJ-02 转换至 WGS 84 / UTM 49N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 广东](https://download.geofabrik.de/asia/china/guangdong.html)
