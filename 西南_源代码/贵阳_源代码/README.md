# 贵阳市地铁步行 1 公里覆盖图

珊瑚红色块估算从贵阳运营地铁站的公开出入口出发、沿步行路网走 1 公里可达的地表范围。深红线表示路网上可达的路段。左图覆盖贵阳全市，右图放大地铁沿线。SVG 含独立的市界、区县界、历史镇街参考边界和站点图层。

## 数据与口径

- 站点按高德线网纳入 1、2、3 号线及 S1 线，共 93 座运营站，换乘站合并。出入口优先使用 OpenStreetMap，并用百度地图的公开站口位置补充。 [高德贵阳线网](https://amap.com/ssr/subway/guiyang-5201) · [贵州广播电视台 S1 线开通报道](https://www.gzstv.com/a/834ae557609744b68c6d39e192b226ef) · [百度地图](https://map.baidu.com/)
- 路网、市界和 10 个区县界来自 Geofabrik 贵州的 OpenStreetMap 快照，原始时间戳为 `2026-12-17T21:20:51Z`，北京时间为 12 月 18 日。 [Geofabrik 贵州](https://download.geofabrik.de/asia/china/guizhou.html) · [© OpenStreetMap contributors，ODbL](https://www.openstreetmap.org/copyright)
- 细灰蓝线采用锐多宝约 2020 年的乡镇、街道和社区服务中心参考底图，含 170 个历史单元。部分城区后来重划，这些线与现行 146 个乡级行政区的范围有出入。图中斜线标记底图和市界之间的数据缺口。所附 `townships.geojson` 是简化后的制图数据，沿用来源的学术研究、教育学习等非商业使用条件。 [锐多宝历史区划下载平台](https://map.ruiduobao.com/) · [贵州省民政厅区划统计](https://mzt.guizhou.gov.cn/xwzx/tzgg/202601/t20260128_89347775.html)

## 计算与限制

在 WGS 84 / UTM 48N 下，将已确认的站口接入可步行道路线段，再用多源最短路计算 1,000 米内的可达路段。部分短距离站前接驳按 `station-access.json` 的道路及出入口资料估算，计入 1,000 米总路程，并用棕色站点标出。皂角坝、贵安站和石板哨缺少可确认的完整站口接入路径，用空心圆标出。其他 90 座站参与计算。

色块使用 8 米地表网格，从可达路段向邻近地表估算，并避开已标注的主要水体、围界和禁入设施。约 30.8 平方公里地表和 792.6 公里步行路段可达。未收录的道路、站口、过街设施以及临时门禁都会影响结果。

## 从源码生成

1. 将 [贵州 PBF 快照](https://download.geofabrik.de/asia/china/guizhou/guizhou-261217.osm.pbf) 放到 `guiyang/guizhou-261217.osm.pbf`。固定快照的 MD5 为 `741215242cd21a2d70a0361ca171c705`。
2. 在本目录使用 Python 3.12 安装固定依赖，再运行生成命令。

   ```powershell
   python -m pip install -r requirements.txt
   python build.py
   ```

3. 打开生成的 `guiyang/guiyang-walk.svg`。构建结束前会检查区界、站点、步行距离、覆盖范围和 SVG 结构。

随源码提供已简化的镇街底图。若持有相同的锐多宝原始归档，可运行 `python guiyang/prepare_townships.py <原始归档.zip>` 重新生成该图层，脚本会核对固定归档的 SHA-256。
