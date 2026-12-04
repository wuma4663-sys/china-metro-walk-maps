# 深圳市地铁步行 1 公里覆盖图

全市图标出深圳 9 个市辖区及大鹏新区，并放大中西部城区。珊瑚红色块是从运营站口出发、沿步行路网走 1 公里以内的地表估算。深红线是相同距离条件下可到达的步行路段。

## 运行

1. 下载 `guangdong-261203.osm.pbf`，放入 `shenzhen/`，与 `extract.py` 同级。程序会按 `guangdong.md5` 校验文件。 [固定版本的广东路网快照](https://download.geofabrik.de/asia/china/guangdong/guangdong-261203.osm.pbf) · [Geofabrik 广东](https://download.geofabrik.de/asia/china/guangdong.html)
2. 在本目录打开 PowerShell，用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

生成文件为 `shenzhen/shenzhen-walk.svg`。依赖与快照准备好后，生成过程可离线运行。

## 数据和计算

- 线网按 2026 年 12 月 4 日核对，包括深圳运营地铁、坪山云巴 1 号线和龙华有轨电车，共纳入 381 个站点。2 号线与 8 号线按贯通服务处理，同名换乘车站合并。 [深圳市交通运输局线路信息](https://jtys.sz.gov.cn/ydmh/jtcx/dtcx_180970/dtxl/content/post_12601090.html) · [高德运营线网数据](https://webapi.amap.com/subway/data/4403_drw_shenzhen.json) · [13 号线二期北延段](https://jtys.sz.gov.cn/jtzx/wycx/dtcx/cxtx/index.html) · [龙华有轨电车](https://www.szlhq.gov.cn/english/life/transportation/content/post_12975328.html)
- 道路、区界、海岸线和水面来自 OpenStreetMap。站口以 OSM 和百度地图公开标注为依据。采用 WGS 84 / UTM 50N 投影，以米为单位。由九个区和大鹏新区边界合并得到制图范围，并单独标出大鹏新区与龙岗区的分界。深汕特别合作区位于汕尾。 [OpenStreetMap 版权和许可](https://www.openstreetmap.org/copyright) · [百度地图](https://map.baidu.com/) · [深圳市行政区划](https://mzj.sz.gov.cn/szmz/pc/bmxx/mzfwzy/xzqh/bmxx/content/post_2925240.html) · [深汕特别合作区行政区划答复](https://www.sz.gov.cn/hdjlpt/detail?pid=3526885&via=pc)
- `route.py` 在有向步行路网上计算到各站口的最短距离。站口至步行路网的接驳计入预算，图中琥珀色车站采用补充接驳估算。门禁、站口开放情况及路网资料的完整度会影响局部估计。
- `shenzhen/station-access.json` 记录了海上田园东、下村和坪山中心云巴站的站口与已绘道路的估算接驳，以及梅龙北的天桥楼梯接入点。龙华有轨电车的其余站位依据 OSM，进站接驳另计 35 米。
- `shenzhen/tiles.py` 使用 8 米网格估算地表可达范围，裁切至深圳市域陆地。桥梁和通道保留为可达路段。 `shenzhen/qa.py` 独立校验最短路、超过 1 公里的绕行样本、区界及矢量输出。
