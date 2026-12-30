"""Stop private details from getting into this repo.

  python3 scripts/check_private.py                  check every file git tracks
  python3 scripts/check_private.py --commits A..B   also check those commits: messages, authors and every line they added

It always looks for email addresses, home folder paths, password manager references and common
kinds of key. It also looks for words from a private list, one regular expression per line, which
is never kept in this repo. The list comes from the PRIVATE_WORDS setting (used on GitHub) or
from the file `private-words` in this copy's .git/info folder. Without a list it says so and
checks the rest.

It prints where a problem is, never the text it found, because the build log can be public.
It catches known words only. Read what you are about to share.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERAL = [
    ('an email address', r'(?<![\w.+-])(?!noreply@github\.com(?![\w.-]))[\w.+-]+@(?!example\.|users\.noreply\.github\.com|noreply\.github\.com|anthropic\.com)[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|gov|edu|io|us|uk)\b'),
    ('a home folder path', r'/(?:Users|home)/(?!runner\b)[a-z][\w.-]+/'),
    ('a password manager reference', r'\bop://\w'),
    ('a private key', r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    ('an access key', r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{40,}|sk-(?:ant-|proj-)?[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16}|xox[abprs]-[\w-]{20,})'),
]


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True).stdout.decode(errors='replace')


def private_words():
    text = os.environ.get('PRIVATE_WORDS', '')
    if not text:
        f = Path(ROOT, git('rev-parse', '--git-path', 'info/private-words').strip())
        text = f.read_text() if f.exists() else ''
    return [w.strip() for w in text.splitlines() if w.strip() and not w.startswith('#')]


def main():
    words = private_words()
    rules = [(name, re.compile(p)) for name, p in GENERAL] + [('a private word', re.compile(w, re.I)) for w in words]
    found = set()

    def look(where, text):
        for name, p in rules:
            if p.search(text):
                found.add((where, name))

    files = [f for f in git('ls-files', '-z').split('\0') if f]
    for f in files:
        look(f'the name of a file in {Path(f).parent}', f)
        path = ROOT / f
        if path.is_file():
            for n, line in enumerate(path.read_text(errors='replace').splitlines(), 1):
                look(f'{f}:{n}', line)

    commits = []
    if '--commits' in sys.argv:
        commits = git('rev-list', *sys.argv[sys.argv.index('--commits') + 1].split()).split()
    for c in commits:
        look(f'the message or author of commit {c[:8]}', git('show', '-s', '--format=%an %ae %cn %ce%n%B', c))
        for line in git('show', '--format=', '--unified=0', c).splitlines():
            if line.startswith('+'):
                look(f'a line added in commit {c[:8]}', line)

    print(f'private check: {len(files)} files, {len(commits)} commits, {len(words)} private words'
          + ('' if words else ' (no private list here, so only the general checks ran)'))
    for where, name in sorted(found):
        print(f'  {where}: {name}')
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main()
