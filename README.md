# AI incident investigator

When a service breaks at night, this agent finds the cause, applies a safe temporary fix, checks that it worked, and
leaves a permanent fix ready for a person to approve in the morning.

**Status**: building [a thin working version](specs/001-thin-version/plan.md). So far there is a small shop that can be
broken on purpose, and a receiver that turns an alert into an incident. Nothing raises alerts or repairs the shop yet.

## Before the first start
Needs Docker Desktop. In PowerShell, from this folder, make the two secrets. They go into `.env`, which git ignores.
Running this again is safe: it adds only what is missing.

```powershell
Add-Content .env ""
foreach ($name in "ALERT_SECRET", "DATABASE_PASSWORD") {
    if (-not (Select-String "^$name=." .env -Quiet)) { Add-Content .env "$name=$([guid]::NewGuid().ToString('N'))" }
}
```

## Try the shop
```powershell
docker compose up --build --detach --wait
docker compose logs --follow customers
```

The second command shows how the test customers' orders go. In another PowerShell window, break the shop and repair it:

```powershell
docker compose exec orders python -m shop.switch on
docker compose exec orders python -m shop.switch off
```

The numbers page is http://localhost:8000/metrics. `docker compose down --volumes` stops everything and forgets the
switch and the incidents.

## Try the receiver
Start it with its database, and send it a prepared alert. Run the last command twice:

```powershell
docker compose up --build --detach --wait receiver
$secret = (Select-String "^ALERT_SECRET=(.+)" .env).Matches[-1].Groups[1].Value
Invoke-WebRequest http://127.0.0.1:8001/webhooks/alertmanager -Method Post -UseBasicParsing -ContentType application/json -InFile agent/tests/alert.json -Headers @{ Authorization = "Bearer $secret" }
```

There is one incident, and its timeline has two lines:

```powershell
docker compose exec database psql -U agent -P pager=off -c "SELECT * FROM incidents" -c "SELECT * FROM timeline_events"
```

## Work on the code
Needs [uv](https://docs.astral.sh/uv/), which installs the right Python by itself. Docker Desktop must be
running: the agent's tests start their own empty database in it.

```powershell
uv run pytest
uv run ruff check
uv run ruff format --check
uv run pyright
```

## Read more
- [Design](docs/architecture/system-design.md)
- [Roadmap](specs/roadmap.md)
- [How work is done here](.claude/sdlc.md)
- [Decisions and what was rejected](.claude/decisions.md)

The way of working follows the method of [OpsAgent](https://github.com/OFF-rtk/OpsAgent), written anew for this project.
