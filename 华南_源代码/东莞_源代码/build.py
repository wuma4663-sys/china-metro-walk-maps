"""Regenerate the Dongguan walking coverage SVG and run its checks."""

from pathlib import Path
import subprocess
import sys


def main():
    project = Path(__file__).resolve().parent
    data = project / 'dongguan'
    snapshot = data / 'guangdong-261211.osm.pbf'
    if not snapshot.is_file():
        raise SystemExit(f'请按 README.md 准备广东路网快照：{snapshot}')

    for script in ('extract.py', 'route_dongguan.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', str(data / script)], cwd=project, check=True)

    print(f'\nSVG: {data / "dongguan-walk.svg"}')


if __name__ == '__main__':
    main()
