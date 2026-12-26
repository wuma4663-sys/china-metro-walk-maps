# 石家庄市地铁步行 1 公里覆盖图

珊瑚红色块估算从运营地铁站的公开出入口沿步行路网走 1 公里可到达的地表范围。深红色表示路网上可达的路段。左图是石家庄全市，右图放大运营地铁沿线。

## 数据与范围

- 纳入运营的 1、2、3 号线共 64 座站，换乘站合并。包括 2026 年 12 月 26 日开通的槐安西路、上庄、东上泽和东洋。站口来自 OpenStreetMap 与百度地图公开信息。 [高德石家庄线网](https://amap.com/ssr/subway/shijiazhuang-1301) · [轨道交通运营公告](https://hbxw.hebnews.cn/news.html?id=652159) · [百度地图](https://map.baidu.com/)
- 步行路网、水系、市界和区县界来自 Geofabrik 河北的 OpenStreetMap 快照，原始时间戳为 `2026-12-25T21:21:35Z`，北京时间为 12 月 26 日。全市图纳入 22 个县级单元，包含辛集市。 [Geofabrik 河北](https://download.geofabrik.de/asia/china/hebei.html) · [© OpenStreetMap contributors，ODbL](https://www.openstreetmap.org/copyright) · [石家庄市概况](https://nyncj.sjz.gov.cn/columns/79c1128d-1fe7-4e73-8282-c208810b34d0/202606/11/b931333c-ea40-42fc-873e-ba5f31803447.html)
- 镇街细线采用约 2020 年的锐多宝历史底图，含 281 个镇、乡、街道和管理区等参考单元。部分镇、乡和街道后来调整过。斜线表示镇街底图与市界之间的数据缺口。仓库内附图层是简化后的制图数据，沿用来源的学术研究、教育学习等非商业使用条件。 [锐多宝历史区划数据](https://map.ruiduobao.com/)

## 计算

坐标使用 WGS 84 / UTM 50N。将可用出入口接入步行路网后，计算最短路程 ≤ 1,000 米的可达路段。部分短距离站前接驳按已知站口和附近道路估算，接驳距离计入总路程。色块使用 8 米地表网格估算，并尽量避开已标注的水体、围界和禁入设施。未收录的步道、过街设施或临时门禁会影响结果。

64 座运营站均参与计算。估算覆盖面积为 25.70 平方公里，可达步行路段共约 741.0 公里。塔坛、南位和嘉华路用了站前接驳估算，图中以棕色站点标出，补充依据保存在 `shijiazhuang/station-access.json`。

## 从源码生成

1. 将 [固定河北路网快照](https://download.geofabrik.de/asia/china/hebei/hebei-261225.osm.pbf) 放入 `shijiazhuang/hebei-261225.osm.pbf`。MD5 为 `be0d8d71f380d30114d68b59f83a08e9`。
2. 使用 Python 3.12 安装依赖并运行。

   ```powershell
   python -m pip install -r requirements.txt
   python build.py
   ```

3. 打开 `shijiazhuang/shijiazhuang-walk.svg`。程序在生成后检查最短路、边界、站点和 SVG 结构。

源码包含简化后的镇街图层。若保留同一份原始区划 ZIP，运行 `python shijiazhuang/prepare_townships.py <原始归档.zip>` 可重新生成该图层。
