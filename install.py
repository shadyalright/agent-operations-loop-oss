#!/usr/bin/env python3
"""Install versioned instructions without overwriting project-owned content."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent
START = b'<!-- agent-operations-loop:start -->'
END = b'<!-- agent-operations-loop:end -->'
BASE = Path('docs/agent-ops')
CORE = ('execution.md', 'improvement.md', 'evaluation.md')
MANIFEST = BASE / 'manifest.json'
PROJECT = BASE / 'project.md'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def version(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d+\.\d+\.\d+', value):
        raise ValueError('Invalid version; expected major.minor.patch')
    return tuple(map(int, value.split('.')))


def block(data):
    if data.count(START) != 1 or data.count(END) != 1:
        raise ValueError('AGENTS.md requires exactly one complete managed block')
    begin, end = data.index(START), data.index(END) + len(END)
    if begin >= data.index(END):
        raise ValueError('AGENTS.md managed markers are reversed')
    return begin, end, data[begin:end]


def safe_path(path):
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ValueError('Symlink path is not supported: ' + str(part))
    for parent in path.parents:
        if parent.exists() and not parent.is_dir():
            raise ValueError('Expected a directory: ' + str(parent))
    if path.exists() and not path.is_file():
        raise ValueError('Expected a regular file: ' + str(path))


def read(path):
    safe_path(path)
    return path.read_bytes() if path.exists() else None


def inspect(target):
    paths = [Path('AGENTS.md'), PROJECT, MANIFEST]
    paths += [BASE / 'core' / name for name in CORE]
    current = {str(p): read(target / p) for p in paths}
    raw = current[str(MANIFEST)]
    manifest = None
    if raw is not None:
        manifest = json.loads(raw)
        if not isinstance(manifest, dict) or manifest.get('schema') != 1:
            raise ValueError('Unsupported manifest schema')
        version(manifest.get('version'))
        hashes = manifest.get('files')
        expected = {str(BASE / 'core' / name) for name in CORE}
        if not isinstance(hashes, dict) or set(hashes) != expected:
            raise ValueError('Invalid managed file list in manifest')
        for name, expected_hash in hashes.items():
            if current[name] is None or digest(current[name]) != expected_hash:
                raise ValueError('Managed file changed or missing: ' + name)
        agents = current['AGENTS.md']
        if agents is None or digest(block(agents)[2]) != manifest.get('agents_block_sha256'):
            raise ValueError('Managed AGENTS.md block changed or missing')
        if current[str(PROJECT)] is None:
            raise ValueError('Project mapping missing: ' + str(PROJECT))
    else:
        agents = current['AGENTS.md'] or b''
        if START in agents or END in agents:
            raise ValueError('Managed AGENTS.md markers exist without a manifest')
        if any(current[str(BASE / 'core' / name)] is not None for name in CORE):
            raise ValueError('Managed core files exist without a manifest')
    return current, manifest


def desired(current, previous):
    release = (SOURCE / 'VERSION').read_text().strip()
    version(release)
    template = (SOURCE / 'templates/AGENTS.md').read_bytes()
    new_block = block(template)[2]
    result = {str(BASE / 'core' / name): (SOURCE / 'core' / name).read_bytes() for name in CORE}
    manifest = {
        'schema': 1, 'version': release,
        'agents_block_sha256': digest(new_block),
        'files': {name: digest(data) for name, data in result.items()},
    }
    if previous:
        if version(release) < version(previous['version']):
            raise ValueError('Downgrade refused; inspect versions before restoring')
        if release == previous['version'] and manifest != previous:
            raise ValueError('Release contents changed without a version increment')
        old = current['AGENTS.md']
        begin, end, _ = block(old)
        result['AGENTS.md'] = old[:begin] + new_block + old[end:]
    elif current['AGENTS.md'] is None:
        result['AGENTS.md'] = template
    else:
        result['AGENTS.md'] = current['AGENTS.md'] + b'\n\n' + new_block + b'\n'
    result[str(PROJECT)] = current[str(PROJECT)] if current[str(PROJECT)] is not None else (SOURCE / 'templates/project.md').read_bytes()
    result[str(MANIFEST)] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    return result, release


def write_file(path, data, before):
    if read(path) != before:
        raise ValueError('Concurrent edit detected: ' + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    safe_path(path)
    fd, temporary = tempfile.mkstemp(prefix='.agent-ops-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
        os.chmod(temporary, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        if read(path) != before:
            raise ValueError('Concurrent edit detected: ' + str(path))
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('plan', 'install', 'check'))
    parser.add_argument('--target', required=True, help='Existing project directory')
    args = parser.parse_args()
    target = Path(os.path.abspath(os.path.expanduser(args.target)))
    for part in (target, *target.parents):
        if part.is_symlink():
            raise ValueError('Symlink target is not supported: ' + str(part))
    if not target.is_dir():
        raise ValueError('Target must be an existing directory')
    if target == SOURCE or SOURCE in target.parents or target in SOURCE.parents:
        raise ValueError('Source and target directories must not overlap')
    current, previous = inspect(target)
    if args.action == 'check':
        if previous is None:
            raise ValueError('Not installed: manifest is missing')
        print('Integrity OK: ' + previous['version'])
        print('Business mapping, tool enforcement and agent behavior are not evaluated.')
        return
    result, release = desired(current, previous)
    changes = {name: data for name, data in result.items() if current[name] != data}
    print('Version ' + release + ' | target: ' + str(target))
    for name in changes:
        print(('CREATE ' if current[name] is None else 'UPDATE ') + name)
    if not changes:
        print('Already up to date.')
    if args.action == 'plan':
        print('Read-only plan; no files changed.')
        return
    # Preflight every input before the first write; the manifest is written last.
    for name, before in current.items():
        if read(target / name) != before:
            raise ValueError('Concurrent edit detected: ' + name)
    for name, data in changes.items():
        write_file(target / name, data, current[name])
    inspect(target)
    print('Installed. Map project.md before using business operations.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as error:
        print('Error: ' + str(error), file=sys.stderr)
        sys.exit(1)
