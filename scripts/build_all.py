"""One command: check the items, generate the build inputs, build every page, validate.

  python3 scripts/build_all.py            build everything
  python3 scripts/build_all.py --layout   also run the browser layout check (slower; needs chromium)

Stops at the first failure. CI runs exactly this.
"""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    print('$', ' '.join(args), flush=True)
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print('  ' + '\n  '.join(out[-6:]) if out else '  ok')
    if r.returncode:
        print('\n'.join(out)); sys.exit(f'FAILED: {" ".join(args)}')


def main():
    run('scripts/check_items.py')
    run('scripts/american_spelling.py', '--check')
    run('scripts/refresh_see_also.py', '--check')
    run('scripts/check_decisions.py', 'pairs')
    run('tests/test_check_decisions.py')
    run('tests/test_model_view.py')
    run('scripts/export.py')
    shutil.rmtree(ROOT / 'site/explain', ignore_errors=True)
    (ROOT / 'site/explain').mkdir(parents=True)
    run('explainers/validate.py')
    run('journey/build.py')
    run('map/build.py')
    run('roles/build.py')
    run('workshop/build.py')
    run('scripts/model_view.py', 'sample')
    run('explainers/render.py')
    run('scripts/redirects.py')
    run('theme/apply.py')
    if '--layout' in sys.argv:
        run('scripts/layout_check.py')
    print('Build complete: site/ is ready to publish.')


if __name__ == '__main__':
    main()
