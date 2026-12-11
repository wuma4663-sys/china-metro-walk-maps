"""Regenerate the Fuzhou walking coverage SVG and run its checks."""

from pathlib import Path
import subprocess
import sys


def main():
    project = Path(__file__).resolve().parent
    data = project / 'fuzhou'
    snapshot = data / 'fujian-261210.osm.pbf'
    if not snapshot.is_file():
        raise SystemExit(f'请按 README.md 准备福建路网快照：{snapshot}')

    for script in ('extract.py', 'route_fuzhou.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', str(data / script)], cwd=project, check=True)

    print(f'\nSVG: {data / "fuzhou-walk.svg"}')


if __name__ == '__main__':
    main()
