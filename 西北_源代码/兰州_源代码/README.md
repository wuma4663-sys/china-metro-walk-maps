# 兰州市地铁步行 1 公里覆盖图

地图标出兰州市 5 区、3 县及 114 个乡镇和街道，附中心城区放大图。线网以 2026 年 12 月 12 日的常态运营为准，纳入 1 号线 20 个站、2 号线 9 个站，东方红广场和五里铺两个换乘站合并后共 27 座车站。[兰州轨道交通官方站点表](https://www.lzgdjt.com/lzgd/serve.jsp) · [高德线网](https://www.amap.com/ssr/subway/lanzhou-6201)

## 复现地图

使用 64 位 Python 3.12。随源码附带本图用到的 OpenStreetMap 路网、站口、水域与区界，来自北京时间 2026 年 12 月 12 日的 Geofabrik 甘肃快照。压缩输入文件 `lanzhou/osm-input-261211.json.gz` 采用 ODbL 许可。[Geofabrik 甘肃](https://download.geofabrik.de/asia/china/gansu.html) · [OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖安装后，构建读取随附输入并可离线运行。程序会生成并校验 `lanzhou/lanzhou-walk.svg`。

已有原始 Geofabrik 快照时，可将 `gansu-261211.osm.pbf` 放入 `lanzhou/`，执行 `build.py --from-pbf` 从原始数据重新提取，程序会核对随附的 MD5。

## 读图与精度

- **深红线**标出沿可步行道路、人行道、桥和通道到最近车站出入口不超过 1 公里的路段。行政边界只用于制图，步行路径可以跨界。
- **珊瑚红色块**按 8 米地表网格估算。步道、站口、过街设施和门禁的绘制完整度会影响局部范围。
- **棕色站点**为张苏滩站，采用沿张苏滩路方向的站前接驳估算，估算距离计入 1 公里预算。
- **细虚线**为乡镇、街道界。全图含 53 个街道、47 个镇、14 个乡。乡镇街道名称可在支持 SVG 悬停的浏览器中查看。边界采用 OpenStreetMap 绘制数据，行政区划数量与甘肃政务服务网公开信息核对。[兰州市行政区划信息查询](https://zwfw.gansu.gov.cn/szgs/bszn/index.do?taskCode=11620100013899414M3622011028000&taskHandleItem=11620100013899414M362201102800001)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `lanzhou/extract.py`、`lanzhou/snapshot.py` | 从原始快照提取要素，或读取随附数据 |
| `stations.py`、`lanzhou/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`lanzhou/route_lanzhou.py`、`lanzhou/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`lanzhou/tiles.py` | 生成覆盖面和可达路段 |
| `lanzhou/draw.py`、`lanzhou/qa.py` | 绘图与校验 |

路网、水域、区界和已有站口采用 OpenStreetMap 数据。站位坐标从 GCJ-02 转换至 WGS 84 / UTM 48N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 甘肃](https://download.geofabrik.de/asia/china/gansu.html)
