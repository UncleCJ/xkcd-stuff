# CLAUDE.md: xkcd-stuff

Repo-wide notes for Claude Code. Each project directory has its own CLAUDE.md for specifics.

## Principle: Claude builds the tool; the tool does the work

> Candidate for the owner's user-level `~/.claude/CLAUDE.md`. Another session handling system-wide
> configuration should move this section there and leave only a pointer here.

This is the owner's default way of developing with Claude:

- **Claude Code develops the system:** code, prompts, schemas, evals and UI.
- **Running the system on content is usage, and the system does it itself.** For example,
  reading a novel or screenplay to produce its data is usage. If that needs judgement, the system
  calls a model through the API as a clearly bounded stage. Its output is cached, reviewable and
  hand-editable, and everything after it stays deterministic.
- **In a dev session, read only small excerpts of the content**, enough to design or debug a
  parser or prompt. Don't ingest whole works or author per-item data by hand. If a request would
  mean doing that, suggest building or extending the stage that should do it.
- **Treat data already authored by hand as gold** for evaluating that stage.
- **Why:** it keeps products reproducible and dev-session token use frugal.

How narrative-charts applies this: see `narrative-charts/CLAUDE.md`, the section "Claude builds the
tool; the tool reads the works".
