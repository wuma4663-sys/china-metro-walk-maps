"""使用随附路网输入重建成都地铁步行覆盖 SVG。"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    data = project / "chengdu"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sichuan", type=Path, help="从指定的原始四川 PBF 快照重新提取")
    snapshot = parser.parse_args().sichuan
    prepare = ("snapshot.py",)
    if snapshot is not None:
        snapshot = snapshot.resolve()
        if not snapshot.is_file():
            parser.error(f"找不到路网快照 {snapshot}。请按 README 下载相应文件。")
        prepare = ("extract.py", str(snapshot))

    steps = (
        prepare,
        ("route_chengdu.py",),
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
    print(f"\nSVG {data / 'chengdu-walk.svg'}", flush=True)


if __name__ == "__main__":
    main()
