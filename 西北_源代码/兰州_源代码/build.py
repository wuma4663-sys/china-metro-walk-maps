"""Regenerate the Lanzhou walking coverage SVG and run its checks."""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-pbf', action='store_true', help='extract from the original dated Geofabrik file')
    args = parser.parse_args()
    project = Path(__file__).resolve().parent
    data = project / 'lanzhou'
    prepare = 'extract.py' if args.from_pbf else 'snapshot.py'
    for script in (prepare, 'route_lanzhou.py', 'tiles.py', 'draw.py', 'qa.py'):
        print(f'\nRunning {script}', flush=True)
        subprocess.run([sys.executable, '-u', str(data / script)], cwd=project, check=True)
    print(f"\nSVG: {data / 'lanzhou-walk.svg'}")


if __name__ == '__main__':
    main()
