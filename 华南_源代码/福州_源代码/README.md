# 福州市地铁步行 1 公里覆盖图

地图标注福州 6 个市辖区、6 个县和县级福清市的边界。右侧放大主城区、长乐和滨海新城。珊瑚红色块是沿步行路网到任一运营站口不超过 1 公里的地表估算，深红线表示符合这一距离的步行路段。

## 运行

1. 下载 `fujian-261210.osm.pbf`，放入 `fuzhou/`，与 `extract.py` 同级。程序使用 `fujian.md5` 校验快照。 [固定版本的福建路网快照](https://download.geofabrik.de/asia/china/fujian/fujian-261210.osm.pbf)
2. 在本目录打开 PowerShell，用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

生成文件为 `fuzhou/fuzhou-walk.svg`。准备好依赖和快照后可离线运行。

## 数据和计算

- 运营线网按 2026 年 12 月 11 日核对，包含 1、2、4、5、6 号线与滨海快线，含 12 月 1 日开通的 6 号线东调段。按可进入的车站设施计，共 106 个站点。两座三叉街站分别落图，对应两处相距约 400 米的独立站口组。 [福州市政府开通公告](https://www.fuzhou.gov.cn/zwgk/gzdt/rcyw/202612/t20261202_5398942.htm) · [高德福州地铁](https://ditu.amap.com/ssr/subway/fuzhou-3501) · [三叉街站换乘指引](https://fzxq.fuzhou.gov.cn/xxgk/xqyw/tpxw/202509/t20250918_5080023.htm)
- 路网、水域、海岸线和行政边界来自 OpenStreetMap。长乐区、连江县、平潭县及福州市界取自 2026 年 12 月 11 日读取的完整 OSM 关系。区县界以福建省民政厅的辖区名单核对。经纬度换算为 WGS 84 / UTM 50N 以米计距。 [福建省民政厅行政区划](https://mzt.fujian.gov.cn/gk/tzgg/202607/t20260710_7176497.htm) · [OpenStreetMap 许可](https://www.openstreetmap.org/copyright) · [Geofabrik 福建](https://download.geofabrik.de/asia/china/fujian.html)
- 站口依据 OSM 和百度地图的公开标注。模型对确认开放的步行道路求最短距离，并把站口至步行路网的接驳计入预算。琥珀色站点含估算接驳，所用道路与开通时暂未开放的站口记录在 `fuzhou/station-access.json`。 [百度地图](https://map.baidu.com/) · [6 号线东调段站口资料](https://fz.bendibao.com/traffic/20261130/81546.shtm)
- 滨海中央商务区站用空心圆标出。该站周边缺少与道路连续相连的可核验步行数据，覆盖图在此处存在数据缺口。其余 105 个站点至少有一个站口接入步行路网。站口、路网和门禁资料的完整度会影响局部着色。
- `fuzhou/tiles.py` 以 8 米网格估算地表，按福州市域陆地和水面裁切。已映射的桥梁等步行路段仍可通过。 `fuzhou/qa.py` 交叉校验最短路、绕行样本、行政边界和矢量图面。
