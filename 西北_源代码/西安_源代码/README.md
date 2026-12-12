# 西安市地铁步行 1 公里覆盖图

按 2026 年 12 月 12 日的运营线网和路网快照制作，收录 12 条编号地铁线路的 247 座车站，换乘站按站去重。223 座在西安市，24 座在咸阳市。地图绘制西安全市和 13 个区县，并单独放大咸阳跨市站周边。西咸新区涉及的镇街按地级市行政边界归属，咸阳市其余区域留白。

## 图层与计算

- 深红线表示从车站出入口出发，沿步行路网最短距离不超过 1,000 米的路段。多源最短路径允许从任一可用出入口进入路网，并计入站前接驳开销。
- 珊瑚红色块以 8 米网格近似表达可到达的地表范围。模型限制水面、道路隔离及建筑和受限地块造成的穿越。
- 246 座站接入步行路网，其中 10 座以棕色点标出站前接驳估算。细柳站附近的已知出入口与快照中的可步行路网无法可靠接合，保留空心站点。
- 虚线表示镇街边界。图中有 188 个镇街的全部或部分范围，其中西安市 171 个，咸阳站点周边 17 个。在浏览器打开 SVG 后可悬停查看镇街和站点名称。
- 镇街几何优先取自 OpenStreetMap。部分缺口用公开的陕西镇街边界补绘，按确认的区县位置、现行名称和已公布的撤并关系筛选并裁切。补充数据含历史边界，局部线位和覆盖可能与现状有差异。例如高陵区姬家街道和榆楚旧辖区的部分细分线位仍有缺口。

## 重新生成

使用 Python 3.12。下载 Geofabrik 的 [陕西 2026-12-11 UTC 快照](https://download.geofabrik.de/asia/china/shaanxi/shaanxi-261211.osm.pbf)，保存到 `xian/shaanxi-261211.osm.pbf`。提取程序会核对 `xian/shaanxi.md5` 中的 MD5。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

如快照保存在其他位置，可以运行 `.\.venv\Scripts\python.exe build.py --shaanxi "D:\data\shaanxi-261211.osm.pbf"`。输出为 `xian/xian-walk.svg`。`build.py` 依次执行路网提取、站点接入、路由、分块计算、SVG 绘制和质量检查。

`xian/amap.json` 固定运营线网记录，`xian/approaches.json` 保存估算接驳所用的出入口和 OSM 道路编号，`xian/township-supplement.geojson` 保存补绘用 WGS84 多边形。

## 数据来源

- 步行路网、地形和主要行政边界。 [OpenStreetMap contributors · ODbL](https://www.openstreetmap.org/copyright) · [Geofabrik 陕西快照](https://download.geofabrik.de/asia/china/shaanxi.html)
- 车站与编号线路，包括 2026 年 6 月开通的西安东站。 [高德西安地铁运营线网](https://amap-pc-ssr.amap.com/ssr/subway/xian-6101) · [陕西日报西安东站报道](https://esb.sxdaily.com.cn/pc/content/202607/04/content_2049595.html)
- 镇街补充几何取自 `shaanxi__shanxixiangzhenjie.parquet`，源文件 SHA-256 为 `ea9ad34ffbc81f2565f6f2fde21b514b265840fb22a3d20f98ee8ffe3ee5ede2`。 [公开边界数据 v2026.06](https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06)
- 镇街名称及撤并关系。 [西安市民政局行政区划代码](https://mzj.xa.gov.cn/zxcx/hzqhcx/61455930f8fd1c0bdc537bf3.html) · [西咸新区行政区划代码](https://www.xixianxinqu.gov.cn/zwgk/zcwd/jycy/1837043830973075457.html) · [陕西省 2015 年乡镇行政区划调整](https://www.xzqh.org/html/show/sn/37684_2.html)
