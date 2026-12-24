# 昆明市地铁步行 1 公里覆盖图

地图绘制昆明市法定行政区内 **14 个县级行政区和 141 个镇街**，附中心城区及运营线网放大图。线网按 2026 年 12 月 24 日的常态运营绘制，收录地铁 1 至 6 号线共 **103 座车站**。1、2 号线首期贯通运营，1 号线南段含通往昆明南火车站的支线。行政底图按法定市界绘制，行政区划调整按现行名录处理。[昆明地铁运营线网](https://www.amap.com/ssr/subway/kunming-5301) · [昆明市交通运输局公开活动报道](https://kunming.yunnan.cn/system/2026/09/28/034161328.shtml) · [昆明市行政区划名录](https://www.xzqh.org/show/china/2025/53/530100.html)

## 读图

- 深红线表示沿可步行道路、人行道、桥和通道到最近可用车站出入口不超过 1,000 米的路段。模型采用多源最短路径，并将站前接驳计入 1,000 米预算。路线可跨镇街和区县边界。
- 珊瑚红色块按 8 米地表网格估算。步道、门禁、建筑及过街设施的绘制完整度会影响局部结果。
- 103 座车站均接入模型路网。棕色标出 7 座采用站前接驳估算的车站，其中昆明南火车站和机场中心站接入已绘制的公共步道，接驳距离含站内通行余量。[昆明南站进出站指南](https://zixun.kunming.cn/c/9475781.shtml) · [昆明机场地面交通](https://km.ynairport.com/zhjt/5749.jhtml)
- 细虚线表示镇街参考边界及海埂片区参考界。浏览器打开 SVG 后可悬停查看镇街和站名。边界以 OpenStreetMap 为主，并按现行村、社区归属归并公开村级几何。局部线位和缺口受原始资料影响。集义街道涉及部分村民小组的边界以村级几何近似，海埂片区以公开社区几何补绘。[东川区调整资料](https://www.xzqh.org/show/china/2025/53/530113.html) · [官渡区街道析置](https://m.kunming.cn/news/c/2023-06-01/13712307.shtml) · [海埂片区资料](https://yn.people.com.cn/n2/2020/0515/c372451-34019726.html)

## 重新生成

使用 64 位 Python 3.12。依赖安装后，构建读取随附的 `kunming/osm-input-261223.json.gz`，可离线运行。压缩输入收录本图使用的 OpenStreetMap 要素，采用 ODbL 许可。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

输出为 `kunming/kunming-walk.svg`。`build.py --yunnan <路径>` 可改用原始 [Geofabrik 云南快照](https://download.geofabrik.de/asia/china/yunnan/yunnan-261223.osm.pbf)。脚本会核对 `kunming/yunnan.md5` 中的校验值。快照时间为北京时间 2026 年 12 月 24 日。

`kunming/amap.json` 固定运营站点，`kunming/approaches.json` 固定估算接驳点使用的步道路段，`kunming/township-boundaries.geojson` 保存参考边界。构建完成后，`kunming/qa.py` 用独立的最短路径求解器验证步行距离，并核对站点、镇街图层和市域裁切。

## 数据来源

- 步行路网、水域、已有站口及主要行政区界来自 OpenStreetMap。站点由 GCJ-02 转换至 WGS 84，采用中央经线 103°E 的横轴墨卡托投影计算米制距离。[OpenStreetMap 版权与 ODbL](https://www.openstreetmap.org/copyright) · [Geofabrik 云南](https://download.geofabrik.de/asia/china/yunnan.html)
- 镇街补充几何取自 `yunnan__yunnanshengcunjijiexian-gj.parquet`，源文件 SHA-256 为 `dcc37aa96863d1951b8e74b90d55a5d6de23642fd22b900a589841603febc39c`。[云南村界数据 v2026.06](https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06)
