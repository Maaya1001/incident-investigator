# AI incident investigator

When a service breaks at night, this agent finds the cause, applies a safe temporary fix, checks that it worked, and
leaves a permanent fix ready for a person to approve in the morning.

**Status**: building [a thin working version](specs/001-thin-version/plan.md). So far there is a small shop that can be
broken on purpose. Nothing watches or repairs it yet.

## Try the shop
Needs Docker Desktop. In PowerShell, from this folder:

```powershell
docker compose up --build --detach --wait
docker compose logs --follow customers
```

The second command shows how the test customers' orders go. In another PowerShell window, break the shop and repair it:

```powershell
docker compose exec orders python -m shop.switch on
docker compose exec orders python -m shop.switch off
```

The numbers page is http://localhost:8000/metrics. `docker compose down --volumes` stops everything and forgets the switch.

## Work on the code
Needs [uv](https://docs.astral.sh/uv/), which installs the right Python by itself.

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
