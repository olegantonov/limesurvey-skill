# LimeSurvey Agent Skill

**Resumo em português.** Skill para agentes de código compatíveis com `SKILL.md`
(como Claude Code e Codex) que deixa quem administra pesquisas no LimeSurvey
listar questionários, exportar respostas e gerenciar participantes pelo agente,
usando a API oficial RemoteControl 2.

- **Leitura e alteração.** A skill lê pesquisas, estatísticas, participantes e
  respostas. Também adiciona participantes, envia convites por e-mail e ativa
  pesquisas; o `SKILL.md` manda o agente fazer essas alterações só quando você
  pedir de forma explícita.
- **Conta de serviço com o menor privilégio.** Use uma conta própria para a
  skill, com acesso apenas ao que a tarefa exige, e não a conta de
  administrador completo.
- **Credenciais na sua máquina.** O agente lê `LIMESURVEY_URL`,
  `LIMESURVEY_USER` e `LIMESURVEY_PASSWORD` das variáveis de ambiente do
  computador onde roda e envia login e senha apenas ao endereço configurado em
  `LIMESURVEY_URL`. O cliente só aceita endereços `https://` e recusa `http://`,
  que mandaria login e senha sem criptografia. A exceção é `http://` para
  `localhost`, `127.0.0.1` ou `::1`, em testes locais.
- **Estado atual.** Versão 2.0.0, só com a biblioteca padrão do Python. Os
  testes automáticos simulam a API e não chamam nenhuma instância real.

O restante deste documento está em inglês.

![How limesurvey-skill works: you ask the agent, the skill calls RemoteControl 2 methods on your LimeSurvey instance and returns tables, JSON or files](docs/how-it-works.svg)

## What it is

limesurvey-skill is a skill for coding agents that read `SKILL.md` files in the
[Agent Skills](https://agentskills.io) format. It gives the agent a Python CLI
and client for the LimeSurvey RemoteControl 2 JSON-RPC API.

It is for people who run surveys on a LimeSurvey instance, such as survey
administrators and researchers, and want an agent to list surveys, export
responses or manage participants.

## What the skill can do

The CLI in `scripts/limesurvey.py` opens an API session with `get_session_key`,
calls one method and releases the session with `release_session_key`.

| Command | RemoteControl method | Effect |
|---|---|---|
| `list-surveys [--username] [--json]` | `list_surveys` | Reads |
| `get-summary <survey_id> [--stat-name]` | `get_summary` | Reads |
| `list-participants <survey_id> [--start] [--limit] [--unused] [--attributes] [--json]` | `list_participants` | Reads |
| `export-responses <survey_id> [--format csv\|json\|pdf\|xls\|doc] [--completion-status] [--heading-type] [--response-type] [--language] [-o]` | `export_responses` | Reads |
| `add-participants <survey_id> [--file] [--no-create-token]` | `add_participants` | Adds participants |
| `invite-participants <survey_id> [--token-ids]` | `invite_participants` | Sends invitation emails |
| `activate-survey <survey_id>` | `activate_survey` | Activates the survey |

Without `--token-ids`, `invite-participants` sends invitations to every eligible
pending participant. `add-participants` reads a JSON file, or standard input
when you omit `--file`. PDF, XLS and DOC exports require `-o`/`--output`.

For methods the CLI does not expose, `scripts/limesurvey_client.py` provides
`LimeSurveySession`, a context manager that opens an API session, gives you a
client that calls any RemoteControl method and releases the session on exit. [references/api_reference.md](references/api_reference.md)
lists the methods and their parameter order.

## Credentials and permissions

- Create a dedicated LimeSurvey service account for the skill, with the least
  privilege the task needs. Do not use a full administrator account.
- The scripts read `LIMESURVEY_URL`, `LIMESURVEY_USER` and `LIMESURVEY_PASSWORD`
  from environment variables on the machine where the agent runs.
- The client sends the login and password only in the `get_session_key` call to
  `LIMESURVEY_URL`. The client accepts only `https://` endpoints and refuses
  `http://`, which would send the login and password unencrypted. Plain
  `http://` is accepted only for `localhost`, `127.0.0.1` and `::1`, for local
  testing.
- `SKILL.md` tells the agent to confirm the endpoint and survey ID before any
  change, and to add participants, send email or activate a survey only when you
  ask for that action.

## Requirements

- Python 3.8 or newer. The scripts use only the standard library.
- A LimeSurvey instance with RemoteControl 2 enabled
- A least-privilege LimeSurvey service account
- Network access to the configured endpoint

## Installation

Install the complete repository as one directory named `limesurvey-skill`.

Claude Code:

```bash
git clone https://github.com/olegantonov/limesurvey-skill.git \
  ~/.claude/skills/limesurvey-skill
```

Codex:

```bash
git clone https://github.com/olegantonov/limesurvey-skill.git \
  ~/.codex/skills/limesurvey-skill
```

For another Agent Skills client, clone the repository into that client's skills
directory. An agent without automatic discovery can read `SKILL.md` and run the
scripts if it has filesystem, shell and network access.

## Configuration

Set these variables in the environment where the agent runs. Keep them out of
prompts, command arguments and version control.

| Variable | Content |
|---|---|
| `LIMESURVEY_URL` | RemoteControl endpoint of your instance, usually ending in `/index.php/admin/remotecontrol` |
| `LIMESURVEY_USER` | Username of the service account |
| `LIMESURVEY_PASSWORD` | Password of the service account |

## Usage

Ask the agent in plain language, for example "export the complete responses of
survey 123456 as CSV". The agent reads `SKILL.md`, runs the matching command and
reports the result.

You can also run the CLI yourself from the repository root:

```bash
python3 scripts/limesurvey.py list-surveys
python3 scripts/limesurvey.py get-summary <survey_id>
python3 scripts/limesurvey.py list-participants <survey_id> --limit 100
python3 scripts/limesurvey.py export-responses <survey_id> --format csv -o responses.csv
python3 scripts/limesurvey.py add-participants <survey_id> --file participants.json
python3 scripts/limesurvey.py invite-participants <survey_id> --token-ids 1,2,3
python3 scripts/limesurvey.py activate-survey <survey_id>
```

The last three commands change data on the server. Check the survey ID and the
scope before you run them.

Python client:

```python
from scripts.limesurvey_client import LimeSurveySession

with LimeSurveySession(endpoint, username, password) as client:
    surveys = client.call("list_surveys", client.session_key)
```

Use `client.decode_base64(...)` for text exports and
`client.decode_base64_bytes(...)` for PDF, XLS, DOC or other binary exports.
JSON-RPC, HTTP and decoding failures raise `LimeSurveyError`. API-level failures
come back as a dictionary with a `status` key.

## Current status

- Version 2.0.0, from the `SKILL.md` metadata.
- `tests/test_limesurvey_client.py` has eight unit tests with a mocked HTTP layer:
  the JSON-RPC payload and timeout, JSON-RPC errors, base64 decoding, binary
  exports and the `https://` check on the endpoint URL. No test calls a real
  LimeSurvey instance.
- GitHub Actions validates the skill with `skills-ref`, compiles the scripts,
  runs the tests and checks `limesurvey.py --help` on each push.

## Project structure

```text
limesurvey-skill/
├── SKILL.md
├── README.md
├── LICENSE
├── docs/
│   └── how-it-works.svg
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
