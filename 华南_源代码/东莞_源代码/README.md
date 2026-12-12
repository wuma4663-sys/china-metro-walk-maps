# 东莞市地铁步行 1 公里覆盖图

全市总览标出东莞的 28 个镇、4 个街道及市界，右图放大地铁沿线。珊瑚红色块为沿步行路网到运营站口不超过 1 公里的地表估算，深红线为符合相同距离条件的步行路段。

## 复现地图

1. 下载 `guangdong-261211.osm.pbf`，放到 `dongguan/` 目录，与 `extract.py` 同级。程序使用 `guangdong.md5` 校验。 [固定版本的广东路网快照](https://download.geofabrik.de/asia/china/guangdong/guangdong-261211.osm.pbf)
2. 用 64 位 Python 3.12 在本目录创建环境、安装依赖，然后运行构建脚本。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

构建生成 `dongguan/dongguan-walk.svg`。取得快照并安装依赖后，地图生成可离线完成。

## 数据和计算

- 运营线网按 2026 年 12 月 12 日核对。东莞 1 号线 25 站、2 号线 15 站，市民中心换乘站合并后共 39 座。 `nearby-metro.json` 保存深莞、穗莞近市界的候选站。其中，仅深圳地铁深理工站在步行 1 公里内连通东莞市域内的路段。 [东莞市交通运输局](https://gdjt.dg.gov.cn/gkmlpt/content/4/4472/post_4472256.html) · [高德东莞线网](https://amap-pc-ssr.amap.com/ssr/subway/dongguan-4419)
- 路网、海岸线、水面、市界及镇街界来自 OpenStreetMap。按东莞市行政区划核对镇街名称。地名在图上省略“镇”和“街道”后缀。生态园一带有约 22.34 平方公里落在市界内、原始镇街面之外，制图保留这一缺口。 [东莞市行政区划](https://www.dg.gov.cn/zjdz/dzgk/xzqh/content/mpost_2824924.html) · [东莞松山湖国土空间总体规划](https://nr.dg.gov.cn/gkmlpt/content/4/4488/post_4488375.html) · [OpenStreetMap 版权和许可](https://www.openstreetmap.org/copyright)
- 站口结合 OpenStreetMap 和百度地图的公开标注。坐标投影至 WGS 84 / UTM 50N，以米计距。 `route.py` 沿道路、人行道、通道和桥梁求最短距离，将站口接驳计入 1 公里预算。缺失的站口、步道和门禁资料会影响局部精度。 [百度地图](https://map.baidu.com/)
- `dongguan/tiles.py` 按 8 米网格估算地表，并将结果裁切至东莞市域。桥梁等步行路段用线保留。 `dongguan/qa.py` 独立校验最短路、绕行样本、镇街边界和矢量输出。
