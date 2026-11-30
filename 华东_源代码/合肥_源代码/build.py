"""Rebuild the Hefei walking coverage SVG and run its checks."""

from pathlib import Path
import subprocess
import sys


def main():
    project = Path(__file__).resolve().parent
    data = project / 'hefei'
    snapshot = data / 'anhui.osm.pbf'
    if not snapshot.is_file():
        raise SystemExit(f'请先按 README.md 准备安徽路网快照：{snapshot}')

    for script in ('extract.py', 'route_hefei.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', str(data / script)], cwd=project, check=True)

    print(f'\nSVG: {data / "hefei-walk.svg"}')


if __name__ == '__main__':
    main()
