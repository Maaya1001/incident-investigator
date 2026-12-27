# AI incident investigator

When a service breaks at night, this agent finds the cause, applies a safe temporary fix, checks that it worked, and
leaves a permanent fix ready for a person to approve in the morning.

**Status**: being designed. There is no product code yet. Next: [a thin working version](specs/001-thin-version/plan.md).

- [Design](docs/architecture/system-design.md)
- [Roadmap](specs/roadmap.md)
- [How work is done here](.claude/sdlc.md)
- [Decisions and what was rejected](.claude/decisions.md)

The way of working follows the method of [OpsAgent](https://github.com/OFF-rtk/OpsAgent), written anew for this project.
