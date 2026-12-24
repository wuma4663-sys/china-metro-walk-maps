# 成都市地铁步行 1 公里覆盖图

地图标出成都 12 个市辖区、5 个县级市、3 个县和 261 个镇街，并附中心城区及 S3 资阳线跨市站点周边放大图。线网按 2026 年 12 月 18 日的公开站点数据制作，收录 16 条地铁线路和 S3 资阳线。按同名站合并后共 364 个站点，其中成都 359 个，资阳 5 个。

## 读图

- 深红线标出沿可步行道路、人行道、桥和通道到最近可用出入口不超过 1,000 米的路段。路由计入站前接驳距离，步行路径可跨越行政边界。
- 珊瑚红色块按 8 米地表网格近似表示覆盖范围。路网、门禁、过街设施和建筑数据的完整度会影响局部结果。
- 363 个站点接入步行路网，其中 171 个站点采用站前接驳估算，以棕色标出。缺少站口坐标时，按站位与附近可步行道路估算接驳，相关长度计入 1,000 米。天府站仅供站内换乘，以空心点标出。[天府站换乘说明](https://m.thepaper.cn/newsDetail_forward_25437878)
- 细虚线表示镇街边界。在浏览器中打开 SVG 可悬停查看镇街和站点名称。镇街几何优先采用 OpenStreetMap，部分缺口由村级边界按镇街合并、裁切补绘，局部线位为近似值。图中还展示与资阳站区相交的部分镇街。

## 复现

使用 64 位 Python 3.12。安装依赖后，构建读取随附的 `chengdu/osm-input-261217.json.gz`，可离线生成地图。该文件保存本图使用的 OpenStreetMap 要素，采用 ODbL 许可。快照时间对应北京时间 2026 年 12 月 18 日。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

`build.py --sichuan <路径>` 可从原始 [Geofabrik 四川 2026-12-17 UTC 快照](https://download.geofabrik.de/asia/china/sichuan/sichuan-261217.osm.pbf) 重新提取。提取前会核对 `chengdu/sichuan.md5` 中的发布方校验值。输出为 `chengdu/chengdu-walk.svg`。构建依次准备路网、接入站点、计算最短距离、分块生成覆盖、绘制 SVG 并校验结果。`chengdu/amap.json`、`chengdu/approaches.json` 和 `chengdu/township-boundaries.geojson` 分别固定了站点数据、站前接驳和镇街几何。

## 数据来源

- 步行路网、站口、水域和主要行政边界来自 OpenStreetMap。采用 WGS 84 横轴墨卡托投影，中央经线为 104°E，以米计算。[OpenStreetMap 版权与 ODbL](https://www.openstreetmap.org/copyright) · [Geofabrik 四川](https://download.geofabrik.de/asia/china/sichuan.html)
- 运营线网、站名和位置参照高德和运营方资料。2 号线收录 2026 年 10 月 30 日启用的龙泉驿火车站。[成都轨道交通集团运营范围](https://static.sse.com.cn/disclosure/bond/announcement/company/c/new/2026-12-14/246572_20261214_W526.pdf#page=57) · [高德成都线网](https://www.amap.com/ssr/subway/chengdu-5101) · [龙泉驿火车站开通](https://cbgc.scol.com.cn/news/8098655)
- 镇街名称与 261 个法定镇街名录对照，功能区按法定区县边界显示。补充几何来自 `sichuan__sichuansheng-cunjie.parquet` 的村级多边形，按现行镇街名称归并，源文件 SHA-256 为 `877e1e299e2443497ec08eee90e7c8e40d8b17a6c79587a5e91f92a8c6d45797`。[成都行政区划名录](https://www.xzqh.org/show/china/2025/51/510100.html) · [四川村界数据 v2026.06](https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06)
