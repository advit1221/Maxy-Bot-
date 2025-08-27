# Volunteer Task Manager

A Discord bot to manage hackathon volunteer tasks.

- Built with Python, `discord.py`, and SQLite
- Secrets via `.env` (`BOT_TOKEN`)
- Simple, beginner-friendly architecture inspired by many community bot repos

## Features

- `/task add <details>`: Create a new task
- `/task claim <task_id>`: Claim an active task
- `/task done <task_id>`: Mark a task as completed (by claimer)
- `/task unclaim <task_id>`: Release your claim (optional)
- `/tasks`: List tasks in an embed grouped by status

Each task has: ID, description, status (`active`, `claimed`, `completed`), claimed user info, and timestamps (`created_at`, `updated_at`, `completed_at`).

## Repository Structure

```
volunteer-task-manager/
├── bot.py               # Bot entrypoint, loads cogs, runs client
├── db.py                # SQLite schema + helper functions
├── cogs/
│   └── task_cog.py      # Slash commands for task management
├── requirements.txt     # Dependencies
├── .env                 # BOT_TOKEN (do not commit real tokens)
├── .gitignore           # Ignore env, db, caches
└── README.md            # This file
```

## Prerequisites

- Python 3.10+
- A Discord bot application and token
- Permission to invite the bot to your server with the `applications.commands` scope

## Setup

1. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment variables:

- Copy `.env` and set your token

```env
BOT_TOKEN=YOUR_DISCORD_BOT_TOKEN
```

4. Run the bot:

```bash
python bot.py
```

On first run, the database `volunteer_tasks.db` is created automatically.

## Usage

Use slash commands in any channel where the bot has access.

- Add a task:
  - `/task add Bring water to registration desk`
- Claim a task:
  - `/task claim 1`
- Complete a task:
  - `/task done 1`
- Unclaim a task:
  - `/task unclaim 1`
- View all tasks:
  - `/tasks`

The `/tasks` command posts an embed with sections:
- 🟢 Active (unclaimed)
- 🔵 Claimed (with volunteer name)
- ✅ Completed (with user and completion time)

## Database

SQLite file: `volunteer_tasks.db`

Table: `tasks`

- `id INTEGER PRIMARY KEY AUTOINCREMENT`
- `description TEXT NOT NULL`
- `status TEXT CHECK(status IN ('active','claimed','completed')) NOT NULL`
- `claimed_by_id TEXT`
- `claimed_by_name TEXT`
- `created_at TEXT NOT NULL` (ISO 8601 UTC)
- `updated_at TEXT NOT NULL` (ISO 8601 UTC)
- `completed_at TEXT` (ISO 8601 UTC)

The schema is created automatically via `init_db()` in `db.py`.

## Notes

- Slash commands are synced globally on startup; Discord may cache command changes for up to an hour. For faster iteration, consider using guild-specific command sync.
- The bot uses minimal intents. If you need member data beyond what interactions provide, enable and pass additional intents.

## Contributing

- Open issues and PRs are welcome.
- Please keep code clear, commented, and beginner-friendly.

## License

MIT

