# 常州市地铁步行 1 公里覆盖图

本项目生成常州全市的步行覆盖 SVG，标出五个市辖区和溧阳市，附中心城区放大图。站点范围采用 2026 年 11 月 30 日运营的常州地铁 1 号线和 2 号线，按换乘站去重后共 43 站。图面在常州市界外留白。

## 复现地图

推荐使用 64 位 Python 3.12。[下载江苏 OpenStreetMap 路网快照](https://download.geofabrik.de/asia/china/jiangsu/jiangsu-261129.osm.pbf)，把 `jiangsu-261129.osm.pbf` 放在与 `extract.py` 同级的 `changzhou/` 目录。快照的发布方 MD5 为 `6421037b9241e4901c9a67a2c230c1b7`。

在包含 `build.py` 的目录打开 PowerShell，执行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

快照保存在其他位置时，可执行 `python build.py --jiangsu D:/data/jiangsu-261129.osm.pbf`。安装依赖并下载快照后，构建过程可以离线运行。程序校验输入并生成 `changzhou/changzhou-walk.svg`。再次运行会覆盖生成的 SVG 和 `.pkl` 中间文件。

## 计算口径

- 采用道路、人行道、桥梁和通道组成的步行路网，计算到最近运营地铁出入口的最短步行距离。计算路径可以跨越行政界线，图面按常州市界裁切。
- 深红线显示步行距离不超过 1 公里的路段。珊瑚红色块按 8 米网格估算地表范围。
- 部分站口到路网的接驳距离采用估算。五星、勤业的补充站口按公布的路口位置估算，常州火车站的公共通道从北广场及枢纽周边接入路网，并计入 85 至 165 米的站厅接驳距离。缺绘的站口、步道和门禁会影响局部边界。在 SVG 中悬停可查看站名和接驳说明。 [常州轨道公司公布的 2 号线试乘站口](https://i.ifeng.com/c/876GV6gu3vp) · [常州火车站站口指南](https://metroman.cc/cities/changzhou/stations/changzhou-railway-station/guide)

## 源文件

| 文件 | 用途 |
| --- | --- |
| `build.py` | 执行完整构建和校验 |
| `changzhou/extract.py` | 提取步行路网、水域、行政边界和站口 |
| `stations.py`、`changzhou/common.py` | 匹配站点及站口、转换坐标 |
| `route.py`、`changzhou/route_changzhou.py` | 处理步行权限和站口接驳，计算最短步行距离 |
| `coverage.py`、`changzhou/tiles.py` | 生成步行覆盖面和可达路段 |
| `changzhou/draw.py`、`changzhou/qa.py` | 绘制 SVG，独立核对最短路、行政边界和制图范围 |

## 数据来源

- 道路、水域、行政边界和部分站口采用 Geofabrik 的江苏 OpenStreetMap 路网快照。 [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright) · [Geofabrik 江苏](https://download.geofabrik.de/asia/china/jiangsu/) · [常州市行政区划](https://www.changzhou.gov.cn/ns_class/zjcz_01_03)
- `changzhou/amap.json` 保存计算所需的运营线路和站点坐标，`changzhou/exits.json` 保存查得的补充站口，`changzhou/estimated-exits.json` 保存根据公开描述估算的站口位置。GCJ-02 坐标转换后，使用以东经 120° 为中央经线的横轴墨卡托投影计算步行距离。 [常州地铁](https://cweb.czmetro.net.cn/) · [高德运营线网](https://www.amap.com/ssr/subway/changzhou-3204) · [百度地图](https://map.baidu.com/)
