# 郑州市地铁步行 1 公里覆盖图

本目录的 Python 源码生成郑州市域 SVG。地图标出中原区、二七区、管城回族区、金水区、上街区、惠济区、中牟县、巩义市、荥阳市、新密市、新郑市和登封市的县级行政边界，并附中心城区放大图。功能区按所在法定区县绘制。

## 运行

1. 将 Geofabrik 的 `henan-261129.osm.pbf` 放进 `zhengzhou/`，与 `extract.py` 同级。程序按 `henan.md5` 校验文件。 [固定日期的河南快照](https://download.geofabrik.de/asia/china/henan-261129.osm.pbf) · [Geofabrik 河南](https://download.geofabrik.de/asia/china/henan.html)
2. 在本目录打开 PowerShell，使用 64 位 Python 3.12 安装依赖并运行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
```

程序生成 `zhengzhou/zhengzhou-walk.svg`。准备好快照和依赖后可离线运行。

## 数据和计算

- 站点按 2026 年 12 月 1 日核对，采用 1、2、3、4、5、6、7、8、10、12、14 号线、城郊线和郑许线。换乘站按站点合并。郑许线市界外站点也进行距离筛查，最终图面裁切到郑州市界。 [郑州地铁站点与运营信息](https://www.zzmetro.com/lines/query/station) · [高德地铁线网](https://w.amap.com/ssr/subway/zhengzhou-4101) · [郑州市情](https://www.zhengzhou.gov.cn/view202501.jhtml)
- OpenStreetMap 提供区界、步行道路、桥、通道、水面及障碍物。补充站口取自百度地图公开标注。坐标统一到 WGS 84 / UTM 49N，以米为单位。 [OpenStreetMap 版权与许可](https://www.openstreetmap.org/copyright) · [百度地图](https://map.baidu.com/)
- `route.py` 从站口在有向步行图上计算最短距离。`zhengzhou/station-access.json` 记录可按站名和编号识别的关闭公告，以及有公开资料支持的站前接驳。资料缺失的短接驳计入步行距离。超出默认接驳距离的少数站口单独估算，图上以琥珀色标记相应车站。郑州航空港站 F、I 口通过西广场接驳，分别按约 438 米和 417 米计。 [郑州航空港站出入口](https://www.zzmetro.com/lines/query/station/zid/10954)
- 珊瑚红色块是按 8 米网格计算的地表可达估算，深红线为步行 1 公里以内的路段。`zhengzhou/qa.py` 独立核对图上最短路、区界、地表裁切和绕行排除样本。站口时段、临时开放状态、门禁及步行路网资料的完整度会影响局部结果。
