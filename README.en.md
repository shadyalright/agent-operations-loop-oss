# Agent Operations Loop

[한국어](README.md)

Install versioned instructions, project mappings, and evaluation checklists into an existing agent project. The Python installer keeps existing `AGENTS.md` content, owns only a marked section and the shared procedure files, and checks those files against a manifest. It stops rather than silently overwriting conflicting edits.

## Try the demo

Use Python 3.9+ and run from the cloned repository:

```sh
python3 examples/quickstart.py
```

The demo creates and removes a temporary fictional project. It checks six installer behaviors, including a read-only plan, preservation of existing rules, an idempotent reinstall, and refusing to overwrite a managed file with a manual edit. It needs no API credentials, account, external package, or live business data after the code is downloaded.

## Install into your own project

Review your existing project instructions and [the installation guide](INSTALL.md) before running `install`. Keep this repository and your project in separate directories.

```sh
python3 install.py plan --target /path/to/your/project
python3 install.py install --target /path/to/your/project
python3 install.py check --target /path/to/your/project
```

`check` verifies files on disk, not whether an agent follows its instructions or whether a tool enforces approvals. The installer does not connect to business systems, run an agent, or send messages. See [verification scope](VERIFICATION.md) and the [fictional commerce example](examples/commerce.md).

[MIT license](LICENSE)
