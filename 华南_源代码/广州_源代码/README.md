# 广州市地铁步行 1 公里覆盖图

地图标出广州市全市 11 个市辖区，附中心城区放大图。线网以 2026 年 12 月 4 日的常态运营为准，包含广州地铁 1 至 14 号线、18 号线、21 号线、22 号线、广佛线和 APM 线。3 号线主支线按一条线路计，14 号线包含知识城支线，同一换乘站合并计数。广州南站注明佛山 2 号线换乘。覆盖面与车站统计采用广州市行政边界，共 295 座运营车站。[广州地铁运营服务](https://cs.gzmtr.com/ckfw/) · [广州地铁集团线网规模](https://www.gzmtr.com/ygwm/gsgk/gsjs/) · [高德线网](https://ditu.amap.com/ssr/subway/guangzhou-4401) · [广州市政府公报](https://www.gz.gov.cn/attachment/7/7950/7950670/10612862.pdf#page=4)

机场南站（T1）暂停对外服务。12 号线中段、13 号线二期西段及 4 号线官桥站处于开通筹备阶段。模型以已开放的车站为起点。海心沙站和大剧院站按常态开放纳入，灯光节期间的临时晚间跳站以当地运营公告为准。[机场南站服务调整](https://www.huadu.gov.cn/gzhdjt/gkmlpt/content/10/10853/post_10853695.html) · [年底开通筹备](https://fgw.gz.gov.cn/tzgg/ywgg/content/post_11130983.html) · [灯光节临时调整](https://news.dayoo.com/gzrbrmt/202612/02/170628_55029887.htm)

## 复现地图

使用 64 位 Python 3.12。下载广东 OpenStreetMap 快照，将 `guangdong-261203.osm.pbf` 放入 `guangzhou/`。构建程序会核对发布方的 MD5。[下载广东路网快照](https://download.geofabrik.de/asia/china/guangdong/guangdong-261203.osm.pbf) · [发布方校验值](https://download.geofabrik.de/asia/china/guangdong/guangdong-261203.osm.pbf.md5)

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

依赖与快照准备好后，构建可离线运行。程序会生成并校验 `guangzhou/guangzhou-walk.svg`。

## 读图与精度

- **深红线**标出沿步行路网到最近车站不超过 1 公里的路段。距离按可步行道路、人行道、桥和通道计算，路径可穿过行政边界。
- **珊瑚红色块**按 8 米地表网格估算。站口、步道、过街通道和门禁的绘制完整度会影响局部结果。
- **棕色站点**共 5 座，采用站前接驳估算。机场北（T2）、新和、坑贝、黄埔大道通过站前估算接入，神岗在已有匹配站口的基础上补充 A 口。随附的 `guangzhou/approaches.json` 记录用于估算的 OSM 步行道路和取点依据。估算距离计入 1 公里预算。[广州地铁站点设施资料](https://www.gz.gov.cn/attachment/7/7792/7792257/10198995.pdf#page=18)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 运行完整构建和校验 |
| `guangzhou/extract.py` | 提取路网、水域、区界和站口 |
| `stations.py`、`guangzhou/common.py` | 转换坐标、匹配运营站口 |
| `route.py`、`guangzhou/route_guangzhou.py`、`guangzhou/approaches.py` | 计算最短步行距离和站前接驳 |
| `coverage.py`、`guangzhou/tiles.py` | 生成覆盖面和可达路段 |
| `guangzhou/draw.py`、`guangzhou/qa.py`、`guangzhou/coastline.py` | 绘图与校验 |

路网、水域、区界和已有站口采用 OpenStreetMap 数据。站位坐标从 GCJ-02 转换至 WGS 84 / UTM 49N，以米计算距离。[OpenStreetMap 版权与 ODbL 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 广东](https://download.geofabrik.de/asia/china/guangdong.html)
