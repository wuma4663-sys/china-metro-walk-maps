# 绍兴市地铁步行 1 公里覆盖图

本目录是绍兴全市版 SVG 的 Python 源码。地图包含越城区、柯桥区、上虞区、新昌县、诸暨市和嵊州市的边界，附柯桥至越城地铁走廊放大图。运营站点按 2026 年 12 月 1 日核对，采用绍兴地铁 1 号线、1 号线支线和 2 号线，计算范围以地铁线网为准。若市界外的运营地铁站口有可达步行路段进入绍兴，也会计入。

## 运行

1. 将 Geofabrik 的 `zhejiang-261129.osm.pbf` 放进 `shaoxing/`，与 `extract.py` 同级。程序会用 `zhejiang.md5` 校验快照。 [原始快照](https://download.geofabrik.de/asia/china/zhejiang/zhejiang-261129.osm.pbf) · [Geofabrik 浙江](https://download.geofabrik.de/asia/china/zhejiang.html)
2. 在本目录打开 PowerShell，使用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

程序会生成 `shaoxing/shaoxing-walk.svg`，安装依赖后可离线运行。

## 计算方法与数据

- `shaoxing/extract.py` 提取步行道路、桥、通道、水域和区县界。`shaoxing/coastline.py` 根据带方向的海岸线区分杭州湾水面与陆地。坐标采用 WGS 84 / UTM 51N，以米为单位。 [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright) · [绍兴市行政区划](https://zjzd.stats.gov.cn/gjtjjsxdcd/sxgk/sxjj/art/2022/art_1bdc1eaf123945928068ec77ea73c01b.html)
- `shaoxing/amap.json` 保存运营站点，`shaoxing/exits.json` 保存补充站口。`route.py` 和 `shaoxing/route_shaoxing.py` 计算沿路到最近站口的最短步行距离，部分缺失的短接驳按已知站口、道路和障碍物估算，并计入距离。 [绍兴运营线网](https://amap-pc-ssr.amap.com/ssr/subway/shaoxing-3306) · [绍兴市轨道交通集团](https://www.sxsmtr.com/) · [百度地图](https://map.baidu.com/)
- 绍兴北站 A 口按公开的枢纽东侧步行通道说明接入北站东路，站厅及通道距离在模型中计为约 520 米。 [枢纽乘车指南](https://www.sohu.com/a/908432267_121123815) · [枢纽工程建设单位](https://www.cscec.com.cn/xwzx_new/zqydt_new/202508/3898583.html)
- `shaoxing/tiles.py` 和 `coverage.py` 用 8 米网格估算可步行地表，`shaoxing/draw.py` 写出带区界的 SVG，`shaoxing/qa.py` 独立校验最短路和图面。珊瑚红色块表示估算可达地表，深红线表示步行距离不超过 1 公里的路段。站口、路网和门禁资料的完整性会影响局部结果。
