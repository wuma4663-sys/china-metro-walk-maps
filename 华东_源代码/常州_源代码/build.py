"""根据江苏 OSM 快照重建常州地铁步行覆盖 SVG。"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    data = project / "changzhou"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jiangsu", type=Path, default=data / "jiangsu-261129.osm.pbf")
    snapshot = parser.parse_args().jiangsu.resolve()
    if not snapshot.is_file():
        parser.error(f"找不到路网快照 {snapshot}。请按 README 下载相应文件。")

    steps = (
        ("extract.py", str(snapshot)),
        ("route_changzhou.py",),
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
    print(f"\nSVG {data / 'changzhou-walk.svg'}", flush=True)


if __name__ == "__main__":
    main()
