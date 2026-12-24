# 重庆市地铁步行 1 公里覆盖图

图中收录重庆轨道交通线网中的 282 座运营车站、14 条线路，包含 2、3 号线单轨、江跳线、璧铜线和 15 号线首通段。换乘站按站名合并，3 号线空港线和 6 号线东站段分别计入主线。图面包括全市总览、中心城区和渝西沿线放大图。

## 路网与边界

- 从车站可用出入口向可步行的道路、步道、台阶和已记录的跨层通道计算多源最短路径。深红线表示 1,000 米内可达路段，珊瑚红色块以 8 米地表网格近似表达覆盖。距离按投影后的路网长度计算，坡度及未记录的垂直距离不计入。
- 269 座站已接入路网。183 座的出入口或站前通道数据存在缺口，用靠近站区的已记录步行路段估算接驳，并把接驳距离计入 1,000 米预算。其余 13 座因缺少可靠连接，用空心点标出。悬停站点可查看名称和估算状态。
- 区县界反映两江新区设立后的 37 个区县。虚线显示名录中 1,028 个乡级行政单位的全部或部分边界，包括乡、镇、街道和民族乡。镇街名称可在 SVG 中悬停查看。
- 镇街边界优先采用与民政名录和补充地理数据一致的 OSM 边界。其余按公开社区村界汇总、按区县界裁切。部分历史社区村界与现行界线有差异，局部线位为制图近似。

## 重新生成 SVG

使用 Python 3.13。将 [GeoFabrik 重庆快照](https://download.geofabrik.de/asia/china/chongqing/chongqing-261217.osm.pbf) 放到 `chongqing/chongqing-261217.osm.pbf`。该快照对应北京时间 2026 年 12 月 18 日，提取时核对 `chongqing/chongqing.md5` 的校验值。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

如果快照存于其他位置，可运行 `.\.venv\Scripts\python.exe build.py --chongqing "D:\data\chongqing-261217.osm.pbf"`。输出为 `chongqing/chongqing-walk.svg`。构建程序会校验步行最短路、边界、站点和 SVG 图层。

源码已包含制图用 `chongqing/township-supplement.geojson`。如需重新汇总镇街，可在首次路网提取后安装 `pyarrow==26.0.1`，运行 `python chongqing/prepare_townships.py <重庆社区村界.parquet>`。脚本会核对源文件的 SHA-256。

## 数据来源

- 运营线网和补充出入口。 [高德重庆轨道线网](https://amap.com/ssr/subway/chongqing-5000) · [15 号线开通报道](https://www.cq.xinhuanet.com.cn/20261113/e46594c1995846ee812e1cd68304e678/c.html) · [江跳线运营情况](https://www.cq.gov.cn/zwgk/zfxxgkml/zdlyxxgk/jt/jtzx/202608/t20260807_15905973.html) · [璧铜线开通站点](https://www.cq.gov.cn/ywdt/jrcq/202501/t20250103_14043422.html)
- 路网、地形和行政边界。市界与合川区的缺失多边形来自同一 OSM 关系的 Nominatim 几何。所附 OSM 衍生地理数据适用 ODbL。 [OpenStreetMap contributors · ODbL](https://www.openstreetmap.org/copyright) · [Geofabrik 重庆快照](https://download.geofabrik.de/asia/china/chongqing.html)
- 现行行政区划及变更。 [重庆市民政局行政区划代码](https://mzj.cq.gov.cn/zwgk_218/zfxxgkml/tzgg/202601/t20260119_15332641.html) · [两江新区区划调整](https://dfz.cq.gov.cn/zwgk_536/zfxxgkml/zcjd/202511/t20251113_15160577.html) · [奉节县夔州街道区划批复](https://www.cq.gov.cn/zwgk/zfxxgkml/szfwj/qtgw/202009/t20200917_8614409.html)
- 补绘采用发布归档中的 `chongqing__chongqingshishequcunjie4490-tongji.parquet`。 [公开社区村界 v2026.06](https://github.com/thedavidweng/china-village-boundaries/releases/tag/v2026.06)
