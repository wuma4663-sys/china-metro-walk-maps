"""根据乌鲁木齐 OSM 快照重建乌鲁木齐地铁步行覆盖 SVG。"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    data = project / "wulumuqi"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xinjiang", type=Path, default=data / "xinjiang-261225.osm.pbf")
    snapshot = parser.parse_args().xinjiang.resolve()
    if not snapshot.is_file():
        parser.error(f"找不到路网快照 {snapshot}。请按 README 下载相应文件。")

    steps = (
        ("extract.py", str(snapshot)),
        ("prepare_townships.py",),
        ("route_wulumuqi.py",),
        ("tiles.py",),
        ("draw.py",),
        ("qa.py",),
    )
    for script, *arguments in steps:
        print(f"\nRunning {script}", flush=True)
        subprocess.run(
            [sys.executable, "-u", str(data / script), *arguments],
            cwd=project,
            check=True,
        )
    print(f"\nSVG {data / 'wulumuqi-walk.svg'}", flush=True)


if __name__ == "__main__":
    main()
