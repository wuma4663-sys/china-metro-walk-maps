# 乌鲁木齐市地铁步行 1 公里覆盖图

图中共 31 座运营站，收录 1 号线、2 号线南门至华山街段和机场捷运的运营站点。南门、国际机场各按一座换乘站计。左图为全市总览，右图放大地铁沿线。

## 步行计算与边界

- 使用 2026 年 12 月 26 日北京时间的 OpenStreetMap 路网。从已标注的出入口或估算的站前接驳点计算多源步行最短路径。深红线标出 1,000 米以内可达路段，珊瑚红色块以 8 米网格估算地表覆盖，两者均以已记录的可步行路网为基础。
- 30 座站接入模型。13 座站采用接驳估算，计入 1,000 米预算。国际机场北站位于北航站区综合交通中心地下，公开路网中的地面步行连接不足，在图中以空心点标出。
- 图中显示全部 8 个区县。虚线标出 111 个乡镇和街道的全部或部分边界，悬停可查看名称。天津路街道、天山机场街道使用对应旧片区的边界作参考。河马泉街道和广兴街街道缺少可核对的现行边界。
- 部分行政区域及飞行区周边的镇街界、出入口或道路记录存在缺口。图上的可达范围会随这些数据更新而变化。

## 重新生成

使用 Python 3.13。下载 [新疆固定路网快照](https://download.geofabrik.de/asia/china/xinjiang/xinjiang-261225.osm.pbf)，放入 `wulumuqi/xinjiang-261225.osm.pbf`。构建程序通过 `wulumuqi/wulumuqi.md5` 核验文件。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照存在其他位置时，可运行 `.\.venv\Scripts\python.exe build.py --xinjiang "D:\data\xinjiang-261225.osm.pbf"`。生成文件为 `wulumuqi/wulumuqi-walk.svg`。构建会重建镇街图层，并校验站点、最短路、市界裁切和 SVG 图层。

## 数据来源

- 运营站点和开通范围。 [高德乌鲁木齐轨道线网](https://amap.com/ssr/subway/wulumuqi-6501) · [2 号线一期北段运营报道](https://www.uetd.gov.cn/c119844/202611/954db38a2cfc432a945c73b6e29b6b7d.shtml) · [机场捷运北航站区换乘](https://finance.sina.cn/2025-04-18/detail-inetphxi8594615.d.html?wm=3049_0015)
- 路网和边界几何。所附 OSM 衍生地理数据适用 ODbL。 [OpenStreetMap contributors · ODbL](https://www.openstreetmap.org/copyright) · [Geofabrik 新疆](https://download.geofabrik.de/asia/china/xinjiang.html)
- 行政区划及镇街名称。 [乌鲁木齐市政府市情](https://www.wlmq.gov.cn/wlmqs/c119048/sq.shtml) · [2026 年行政区划名录](https://xzqh.org/show/china/2026/65/650100.html)
