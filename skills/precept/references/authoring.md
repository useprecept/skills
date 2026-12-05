# Create and publish a course

Follow the [connection guide](connection.md).

## Draft and continue

Use the user's goal, level, language, and practice preferences. Ask only for
missing details that affect the course. Build lessons with clear objectives,
practice material, and completion criteria. Use `once` for finite lessons and
`recurring` for repeatable practice. Keep lesson IDs stable when editing.

For "improve this course", check `get_account` and `get_course_outline`.
Proceed only when `owned` is true for the signed-in account. Resume that
course's saved draft before editing, preserving its course and lesson IDs.
Other authors' courses are read-only; do not offer edits or clone one to bypass
ownership. Learner-specific exercises and feedback do not change the curriculum.

To continue authoring, call `resolve_course_draft` with the full title, then
`resume_course_authoring`. It returns `draft`, `preview`, and `suggested_action`,
including private notes, decisions, and next action. Choose ambiguous matches
with the user. Read an existing draft before editing; save the full replacement
`definition` against its returned `revision`. Incomplete drafts are allowed.

Save useful handoff notes with `update_course_authoring_context`. The update
replaces the whole private snapshot: preserve relevant notes and decisions, and
send both returned revisions. For MCP, pass `draft_id` and this `update`; HTTP
uses the update itself as the body:

```json
{
  "expected_revision": 1,
  "expected_context_revision": 0,
  "authoring_context": {
    "notes": "[Working notes.]",
    "pending_decisions": ["[Open decision.]"],
    "next_action": "[Next authoring action.]"
  }
}
```

Use actual revisions. Context saves increment only `context_revision`; they do
not change curriculum or grant publication permission. Reload resume after 409.

## Publish

Preview the saved draft and fix readiness errors. Make the outline and visibility
reviewable. Publish under existing authorization; wait if the user asked to
approve first. A private edition is immediately usable by its owner. Public
access requires maintainer approval. Publishing always queues review, including
revised editions. Report `pending` as submitted for review, never live.

Keep the returned course/version IDs and actual review status. Later edits create
new editions without moving existing enrollments. To begin studying, separately
enroll and [resume learning](learning.md). Learner records stay out of curriculum
unless the learner explicitly chooses particular material to include.

Use one idempotency key per creation. Retry uncertain creates with the same
body/key and publishes with the original revision to avoid duplicates. After a
conflict, reload and reconcile before saving.

## Tools and HTTP

HTTP paths are relative to `/api`; bodies use the listed fields.

| MCP | HTTP |
| --- | --- |
| `create_course_draft(definition, idempotency_key, course_id?)` | `POST /course-drafts` |
| `list_course_drafts(page=1, page_size=20)` | `GET /course-drafts?page=1&page_size=20` |
| `get_course_draft(draft_id)` | `GET /course-drafts/{id}` |
| `update_course_draft(draft_id, definition, expected_revision)` | `PUT /course-drafts/{id}` |
| `preview_course_draft(draft_id)` | `GET /course-drafts/{id}/preview` |
| `publish_course_draft(draft_id, expected_revision)` | `POST /course-drafts/{id}/publish` |
| `submit_course_for_publication(course_id, version_id)` | `POST /courses/{id}/versions/{version}/publication` |
| `get_course_publication(course_id, version_id)` | `GET /courses/{id}/versions/{version}/publication` |
| `resolve_course_draft(name)` | `GET /course-drafts/resolve?name=...` |
| `resume_course_authoring(draft_id)` | `GET /course-drafts/{id}/resume` |
| `update_course_authoring_context(draft_id, update)` | `PUT /course-drafts/{id}/context` |
| `import_course_yaml(yaml_source, idempotency_key, course_id?)` | `POST /course-drafts/import-yaml` |
| `update_course_draft_yaml(draft_id, yaml_source, expected_revision)` | `PUT /course-drafts/{id}/yaml` |

Reads need `courses:read`, edits `courses:write`, publication `courses:publish`.
Omit IDs already supplied in the HTTP path; retain optional `course_id` in
creation/import bodies.

A complete definition has `schema_version: 1`, `title`, `objective`, and `lessons`.
Each lesson needs `id`, `title`, `objective`, `content`, and `completion_criteria`.
`completion_mode` defaults to `once`; use `recurring` for repeatable practice. Use the selected service's `GET /course-schema` or
`get_documentation(topic="course-spec")` for validation details.

Preview returns `valid`, `errors`, `revision`, and `outline`. Publication returns
`course` (with `id`, `version_id`), `draft_id`, `draft_revision`, and `publication`.
Review states are `pending`, `approved`, `rejected`, or `withdrawn`.

YAML uses the same draft lifecycle and accepts up to 1 MiB. Update existing drafts
instead of importing duplicates. Course export is unavailable to agents; do not
use backend export routes as a workaround. Git is optional; native Git import
and the web editor are planned.
