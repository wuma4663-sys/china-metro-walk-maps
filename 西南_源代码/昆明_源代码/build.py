"""使用随附路网输入重建昆明地铁步行覆盖 SVG。"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    data = project / "kunming"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--yunnan", type=Path, help="从指定的原始云南 PBF 快照重新提取")
    snapshot = parser.parse_args().yunnan
    prepare = ("snapshot.py",)
    if snapshot is not None:
        snapshot = snapshot.resolve()
        if not snapshot.is_file():
            parser.error(f"找不到路网快照 {snapshot}。请按 README 下载相应文件。")
        prepare = ("extract.py", str(snapshot))

    steps = (
        prepare,
        ("route_kunming.py",),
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
    print(f"\nSVG {data / 'kunming-walk.svg'}", flush=True)


if __name__ == "__main__":
    main()
