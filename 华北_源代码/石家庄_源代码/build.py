"""Regenerate the Shijiazhuang walking coverage SVG and run its checks."""

from pathlib import Path
import subprocess
import sys


def main():
    project = Path(__file__).resolve().parent
    data = project / 'shijiazhuang'
    snapshot = data / 'hebei-261225.osm.pbf'
    if not snapshot.is_file():
        raise SystemExit(f'请按 README.md 准备河北路网快照：{snapshot}')

    for script in ('extract.py', 'route_shijiazhuang.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', str(data / script)], cwd=project, check=True)

    print(f'\nSVG: {data / "shijiazhuang-walk.svg"}')


if __name__ == '__main__':
    main()
