# Precept skill

One skill for discovering courses published by others, creating and publishing
your own, and learning through AI chat with durable private progress. This
skill is distributed from `useprecept/skills`; its installable name is **`precept`**.

[Precept](skills/precept/SKILL.md) chooses the workflow from your request. Its
focused references cover discovery, authoring/publication, and learning/review.
Shared connection rules keep the same service and account across those workflows.
You can find a course and study it, or create, publish, and start one without
switching skills.

The skill uses an existing Precept MCP connection or a permitted HTTP client.
Public discovery is anonymous. Private operations use scoped Precept OAuth linked
to the same GitHub account as the website, without a Precept password.

## Install from this checkout

The unified skill and server tools are local changes until their repositories
are pushed and Precept is deployed. Test the local checkout first:

```sh
npx skills add /path/to/skills-checkout --skill precept -a codex
```

Use `-a claude-code` for Claude Code, and `-g` for global availability. Start a
fresh agent session after installation. Replace earlier separate skill installations with `precept` to avoid competing
course instructions. This repository does not modify agent profiles automatically.

After publication, install with:

```sh
npx skills add useprecept/skills --skill precept -a codex
```

Publish this checkout to `useprecept/skills` on the `main` branch, preserving
`skills/precept/` and all referenced files. The local checkout directory may keep
its current name. The website's `https://precept.page/llms.txt` links to the raw
skill and workflow Markdown in that repository. Agents may read those links for
the current chat without installing the package; installation is optional.
Reading instructions or installing a skill does not connect an account or grant
additional client capabilities.

## Connect the local service

Start the neighboring Precept service project with `make dev`. It runs in the foreground;
`make init` performs initial setup and starts in the background. The backend
defaults to `http://localhost:8000`, with MCP at `http://localhost:8000/mcp/`.
Use your configured backend port when different. A hosted AI client's localhost
is separate from your computer and needs a reachable HTTPS deployment.

For a matching MCP connection, call `get_account` and complete OAuth through
GitHub and the Precept consent page. Register/consent to the scopes needed for
the intended work:

| Workflow | Scopes |
| --- | --- |
| Verify identity | `account:read` |
| Read own courses and drafts | `courses:read` |
| Author and publish | `courses:read courses:write courses:publish` |
| Learn and resume | `courses:read progress:read progress:write` |

Default OAuth registration requests only `account:read`. Installing a skill does
not expand an existing grant. Reconnect with registration and consent covering
the needed scopes. HTTP uses the same OAuth grants; keep bearer credentials in
client configuration, never in chat or course files.

Without MCP, provide an HTTP API base in the request or set
`PRECEPT_API_URL=http://localhost:8000/api` in trusted agent configuration. The
current request overrides configuration, which overrides `https://precept.page/api`.
This variable is a convention read by the agent. An HTTP override does not reconfigure MCP, and
failure on a chosen local service never switches silently to production.

## Discover a course

```text
Use $precept to find courses for [learning goal] published by other authors.
Compare the lesson outlines before I choose one.
```

Discovery does not enroll you. After you choose, ask the same skill to start the
course. It enrolls the selected edition, reads resume, and saves each exercise
before assigning it. Public courses share curriculum; progress, submissions,
feedback, and tutor notes remain private to each learner.

## Create, publish, and learn

```text
Use $precept to create a course for [learning goal].
Keep it small and show me the outline before publishing a private edition.
```

After reviewing the outline:

```text
Publish that private edition, then start it.
Give me one exercise at a time and save my progress.
```

Leave an exercise unanswered. In a fresh chat:

```text
Use $precept to continue course [course title].
```

The skill resolves that exact title, reads the pinned checkpoint, and recovers
the saved prompt. It saves your actual answer and a linked correction. Each course keeps independent progress. Save failures are reported without claiming
persistence. New chats never reset enrollment.

Private publication is immediately usable by its owner. Public submission occurs
only when requested, queues an immutable edition for trusted review, and becomes
searchable after approval. Publishing shares curriculum, not personal records.

## Continue authoring across chats

Drafts keep private notes, pending decisions, and a next action, with context
revision separate from curriculum revision:

```text
Use $precept to continue authoring course [course title].
Read my saved draft and authoring notes before making changes.
```

The skill resolves the unpublished draft and resumes authoring, rather than
looking only in the learning library. It imports/edits course YAML and exports
drafts or immutable editions. Git is optional. Authoring notes stay outside YAML,
published curriculum, and learner progress. Native Git course import and the
manual YAML web editor remain tracked in the server repository's
`docs/COURSE_AUTHORING_TODO.md`.

## Validate

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python scripts/validate.py --live-api http://localhost:8000/api --allow-empty
```

Offline validation checks the single package, internal links, examples, positive
and negative course contracts, and workflow scenario structure. The optional
live check uses bounded anonymous public reads. An empty catalog explicitly skips
material checks. It creates no courses or enrollments.

The neighboring server suite verifies OAuth authoring/publication, cross-transport
saves, independent checkpoints, and exact exercise/answer/correction recovery.
These deterministic checks do not measure installed-agent instruction following.
Fresh-agent evaluation and real hosted OAuth remain operational checks. See
[evaluation guidance](evals/README.md).
# skills
