# LimeSurvey Agent Skill

A portable [Agent Skills](https://agentskills.io) package for automating
LimeSurvey through the official RemoteControl 2 JSON-RPC API. The skill uses
standard `SKILL.md`, `scripts/`, and `references/` conventions and contains no
runtime dependency on a specific model or agent framework.

## Capabilities

- Discover surveys and retrieve summary statistics
- Export responses as CSV, JSON, PDF, XLS, or DOC
- List and add participants
- Send invitations to selected or pending participants
- Activate surveys
- Use the bundled Python client for additional RemoteControl methods

## Requirements

- Python 3.8 or newer
- A LimeSurvey instance with RemoteControl 2 enabled
- A least-privilege LimeSurvey account
- Network access to the configured endpoint

The implementation uses only the Python standard library.

## Installation

Install the complete repository as one directory named `limesurvey-skill`.

For Claude Code:

```bash
git clone https://github.com/olegantonov/limesurvey-skill.git \
  ~/.claude/skills/limesurvey-skill
```

For Codex:

```bash
git clone https://github.com/olegantonov/limesurvey-skill.git \
  ~/.codex/skills/limesurvey-skill
```

For another Agent Skills-compatible client, copy or clone the repository into
that client's skills directory. An agent without automatic skill discovery can
still read `SKILL.md` and run the bundled scripts when it has filesystem, shell,
and network access.

## Configuration

Keep credentials outside prompts and source control:

```bash
export LIMESURVEY_URL='https://survey.example.com/index.php/admin/remotecontrol'
export LIMESURVEY_USER='service_account_username'
export LIMESURVEY_PASSWORD='service_account_password'
```

## CLI examples

Run commands from the repository root, or use absolute script paths:

```bash
python3 scripts/limesurvey.py list-surveys
python3 scripts/limesurvey.py get-summary 123456
python3 scripts/limesurvey.py list-participants 123456 --limit 100
python3 scripts/limesurvey.py export-responses 123456 --format csv -o responses.csv
python3 scripts/limesurvey.py add-participants 123456 --file participants.json
python3 scripts/limesurvey.py invite-participants 123456 --token-ids 1,2,3
python3 scripts/limesurvey.py activate-survey 123456
```

Invitations, participant changes, activation, and deletion are remote mutations.
Review the target survey and intended scope before running them.

## Python example

```python
from scripts.limesurvey_client import LimeSurveySession

with LimeSurveySession(endpoint, username, password) as client:
    surveys = client.call("list_surveys", client.session_key)
```

Use `client.decode_base64(...)` for text exports and
`client.decode_base64_bytes(...)` for PDF, XLS, DOC, or other binary exports.

## Project structure

```text
limesurvey-skill/
├── SKILL.md
├── README.md
├── LICENSE
├── scripts/
│   ├── limesurvey.py
│   └── limesurvey_client.py
├── references/
│   ├── api_reference.md
│   └── examples.md
└── tests/
    └── test_limesurvey_client.py
```

## Documentation

- [Skill instructions](SKILL.md)
- [RemoteControl method reference](references/api_reference.md)
- [Practical examples](references/examples.md)
- [Agent Skills specification](https://agentskills.io/specification)
- [LimeSurvey RemoteControl 2 manual](https://www.limesurvey.org/manual/RemoteControl_2_API)
- [LimeSurvey API reference](https://api.limesurvey.org/classes/remotecontrol-handle.html)

## License

MIT License. See [LICENSE](LICENSE).

Created by **Daniel Marques** ([@olegantonov](https://github.com/olegantonov)).
