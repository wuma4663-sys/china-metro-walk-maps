"""Regenerate the Shaoxing walking coverage SVG and run its checks."""

from pathlib import Path
import subprocess
import sys


def main():
    project = Path(__file__).resolve().parent
    data = project / 'beijing'
    snapshot = data / 'beijing-261130.osm.pbf'
    if not snapshot.is_file():
        raise SystemExit(f'请按 README.md 准备北京路网快照：{snapshot}')

    for script in ('extract.py', 'route_beijing.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', str(data / script)], cwd=project, check=True)

    print(f'\nSVG: {data / "beijing-walk.svg"}')


if __name__ == '__main__':
    main()
