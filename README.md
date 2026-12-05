# Precept

Learn with your AI. Keep your place across chats.

Find courses published by others, create your own, and keep your exercises,
answers, and feedback in one private learning record.

## Get started

Send your agent [Precept's agent instructions](https://precept.page/llms.txt)
and tell it what you'd like to learn. Connect your account when prompted.

You can also install the skill:

```sh
npx skills add useprecept/skills --skill precept -a codex
```

Use `-a claude-code` for Claude Code. Your agent needs a Precept MCP connection
or an HTTP client. See [connection details](skills/precept/references/connection.md).

## Try it

Replace the brackets with your own goal or saved course title:

```text
Use $precept to find courses for [learning goal].
Use $precept to create a course for [learning goal] and submit it for review.
Use $precept to continue course [course title].
Use $precept to continue authoring course [course title].
```

Only owners can improve their courses. Published editions await maintainer review;
owners can study privately while pending. Agent export is disabled.
Your progress, answers, and notes stay private.
A new chat picks up your saved work.

## Development

Install from this checkout with `npx skills add . --skill precept -a codex`.

```sh
make setup
make format
make check
```

Dev dependencies stay in `.venv`; no activation is needed for Make commands.

See [evaluation notes](evals/README.md) for what these checks cover.
[MIT license](LICENSE).
