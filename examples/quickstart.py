#!/usr/bin/env python3
"""Reproduce installer behavior on a temporary, fictional project."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parents[1]
BASE = Path('docs/agent-ops')
VERSION = (SOURCE / 'VERSION').read_text(encoding='utf-8').strip()


def ensure(condition, message):
    if not condition:
        raise RuntimeError(message)


def call(action, target, expected=0):
    process = subprocess.run(
        [sys.executable, str(SOURCE / 'install.py'), action, '--target', str(target)],
        capture_output=True, text=True, timeout=10, check=False,
    )
    ensure(process.returncode == expected, f'{action}: {process.stdout}\n{process.stderr}')
    return process.stdout, process.stderr


def snapshot(target):
    return {
        str(file.relative_to(target)): (file.read_bytes(), file.stat().st_mtime_ns)
        for file in target.rglob('*') if file.is_file()
    }


def main():
    with TemporaryDirectory(prefix='agent-ops-demo-') as folder:
        target = Path(folder).resolve()
        existing_rules = b'# Demo Store\r\n\r\nNever send a message without operator approval.\r\n'
        project_mapping = b'# Fictional project only\nNo external tools are connected.\n'
        (target / 'AGENTS.md').write_bytes(existing_rules)
        (target / BASE).mkdir(parents=True)
        (target / BASE / 'project.md').write_bytes(project_mapping)

        before = snapshot(target)
        stdout, _ = call('plan', target)
        ensure('Read-only plan' in stdout and snapshot(target) == before, 'Plan changed files')
        print('PASS 1: plan does not write to the project.')

        call('install', target)
        rules = (target / 'AGENTS.md').read_bytes()
        ensure(rules.startswith(existing_rules), 'Existing AGENTS.md bytes were changed')
        ensure(rules.count(b'<!-- agent-operations-loop:start -->') == 1, 'Missing or repeated managed block')
        ensure((target / BASE / 'project.md').read_bytes() == project_mapping, 'Project mapping was changed')
        print('PASS 2: install preserves existing instructions and project mapping.')

        manifest = json.loads((target / BASE / 'manifest.json').read_text(encoding='utf-8'))
        stdout, _ = call('check', target)
        ensure(manifest['version'] == VERSION and f'Integrity OK: {VERSION}' in stdout, 'Unexpected installed version')
        print(f'PASS 3: check verifies the installed manifest ({VERSION}).')

        installed = snapshot(target)
        stdout, _ = call('install', target)
        ensure('Already up to date' in stdout and snapshot(target) == installed, 'Reinstall rewrote files')
        print('PASS 4: reinstall does not rewrite unchanged files.')

        managed = target / BASE / 'core' / 'execution.md'
        original_content = managed.read_bytes()
        managed.write_bytes(original_content + b'\nFictional manual edit for conflict test.\n')
        modified = snapshot(target)
        call('check', target, expected=1)
        call('install', target, expected=1)
        ensure(snapshot(target) == modified, 'Conflict was overwritten')
        print('PASS 5: check detects a manual edit; install refuses to overwrite it.')

        managed.write_bytes(original_content)
        call('check', target)
        print('PASS 6: restoring the original bytes restores integrity.')

    print('No model, network, business data, or external tool was used.')


if __name__ == '__main__':
    main()
