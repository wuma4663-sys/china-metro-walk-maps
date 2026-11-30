# 宁波市地铁步行 1 公里覆盖图

地图展示宁波全市 6 个市辖区、2 个县和 2 个县级市，并附中心城区放大图。站点取自 2026 年 11 月 30 日运营线网，包含 1–8 号线及 12 号线，换乘站按同名合并，共 179 站。

## 复现地图

使用 64 位 Python 3.12。下载浙江 OpenStreetMap 路网快照，把 `zhejiang-261129.osm.pbf` 放在 `ningbo/` 目录。构建时会核对 `ningbo/zhejiang.md5` 里的发布方校验值。[下载浙江路网快照](https://download.geofabrik.de/asia/china/zhejiang/zhejiang-261129.osm.pbf) · [发布方 MD5](https://download.geofabrik.de/asia/china/zhejiang/zhejiang-261129.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

安装依赖和下载快照后，构建可离线运行。程序会重建中间文件、步行路网及覆盖面，生成并校验 `ningbo/ningbo-walk.svg`。

## 读图与精度

- **深红线**标出到最近地铁出入口的最短步行距离不超过 1 公里的路段。计算按可步行道路、人行道、桥和通道进行，路径可穿过行政区界。
- **珊瑚红色块**是按 8 米地表网格估算的覆盖范围。局部边界受小路、过街通道及门禁的绘制完整度影响。
- **棕色站点**在计算中加入了站前接驳估算。对于路网缺绘处，`ningbo/approaches.json` 记录公开站口或站区方位与对应的 OSM 道路。模型从指定路段开始计算，并从 1 公里预算中先扣除估算的接驳距离。可在 SVG 上悬停查看站名和提示。[2 号线站口资料](https://orientalningbo.zainanjing365.com/siteapp/gdmm/jsp?appscheme=gdmm-zainingbo&id=87485&method_name=shareJsp&service_name=gdmmArticle) · [现由 5 号线运营段的站口资料](https://www.sohu.com/a/789046497_121124427) · [云龙站接驳](https://news.cnnb.com.cn/system/2025/05/09/030667939.shtml) · [12 号线站区资料](https://www.cnnb.com.cn/yongpai/static_pages/news/2026/09/11/6aa3e2c0e4b04eaba4145d8c.html)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 从已固定版本的输入生成并校验 SVG |
| `ningbo/extract.py`、`ningbo/coastline.py` | 提取道路、区界、水域及站口，处理海岸线 |
| `stations.py`、`ningbo/common.py` | 处理站名、匹配站口、转换坐标 |
| `route.py`、`ningbo/route_ningbo.py`、`ningbo/approaches.py` | 计算最短步行距离与站前接驳 |
| `coverage.py`、`ningbo/tiles.py` | 生成覆盖面与可达路段 |
| `ningbo/draw.py`、`ningbo/qa.py` | 绘制 SVG，校验最短路、行政区界和矢量图层 |

## 数据来源

路网、水域、海岸线、行政区界及多数站口来自 OpenStreetMap 的浙江快照。运营站点由高德地铁线网核对，坐标从 GCJ-02 转换到 WGS 84 / UTM 51N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 浙江](https://download.geofabrik.de/asia/china/zhejiang.html) · [高德宁波运营线网](https://maps.amap.com/ssr/subway/ningbo-3302) · [12 号线开通信息](https://news.cnnb.com.cn/system/2026/09/23/030817912.shtml) · [宁波市行政区划](https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web3426/site/attach/0/2503131607035181.pdf)
