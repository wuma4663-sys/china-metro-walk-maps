"""根据重庆 OSM 快照重建重庆地铁步行覆盖 SVG。"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    data = project / "chongqing"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chongqing", type=Path, default=data / "chongqing-261217.osm.pbf")
    snapshot = parser.parse_args().chongqing.resolve()
    if not snapshot.is_file():
        parser.error(f"找不到路网快照 {snapshot}。请按 README 下载相应文件。")

    steps = (
        ("extract.py", str(snapshot)),
        ("route_chongqing.py",),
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
    print(f"\nSVG {data / 'chongqing-walk.svg'}", flush=True)


if __name__ == "__main__":
    main()
