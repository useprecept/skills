# Learn and review

Follow the [connection guide](connection.md).

## Pick up saved work

Resolve the full course title in the learner's library, then call `resume_course`.
For a first start, enroll in the course the user chose, then resume. Repeated enrollment preserves progress. Use the pinned edition from
`course.version_id` / `progress.course_version_id` for lesson reads.

Resume includes `progress`, `current_lesson`, `open_activity`, `tutor_note`,
`recent_events`, `review_due`, `material_available`, and `suggested_action`. Recover the exact open
exercise. If it has a submission, give feedback on that saved answer; otherwise
present the saved prompt and wait. When none is open, use the checkpoint and
recent work to choose what to practice next.

## Save each step

1. Save the exact exercise before assigning it. Give one at a time unless asked otherwise.
2. Save the answer verbatim with `submission.reply_to = exercise.id`.
3. Save feedback with `feedback.reply_to = submission.id`, using the latest submission and the same lesson ID.
4. Record `lesson_completed` when its criteria are met. Feedback alone does not complete a lesson; recurring lessons remain available.

Track each returned revision and event ID. Retry uncertain writes with the same
body/key. On 409, reload resume and reconcile the saved exercise or answer.
Report save failures; do not claim progress was saved or advance the checkpoint.
Keep save acknowledgements brief.

## Tools and HTTP

HTTP paths are relative to `/api`.

| MCP | HTTP |
| --- | --- |
| `resolve_my_course(name)` | `GET /me/courses/resolve?name=...` |
| `list_my_courses(page=1, page_size=20)` | `GET /me/courses?page=1&page_size=20` |
| `start_course(course_id, version_id?)` | `POST /me/courses` with those fields |
| `resume_course(course_id)` | `GET /me/courses/{id}/resume` |
| `get_lesson(course_id, version_id, lesson_id)` | `GET /courses/{id}/versions/{version}/lessons/{lesson}` |
| `record_practice(course_id, record)` | `POST /me/courses/{id}/practice` with `record` as the body |
| `search_practice_history(course_id, filters?)` | `GET /me/courses/{id}/history` with filter query parameters |
| `get_activity(activity_id, before_revision?, limit=20)` | `GET /me/activities/{id}?limit=20&before_revision=...` |

Example MCP save; replace IDs, revision, key, and prompt with actual values:

```json
{
  "course_id": 1,
  "record": {
    "expected_revision": 0,
    "idempotency_key": "unique-operation",
    "event": {
      "kind": "exercise",
      "lesson_id": "lesson-1",
      "content": "[Exact exercise prompt.]"
    },
    "next_action": "Wait for the learner's answer."
  }
}
```

A save returns `progress` and `event`. Other event kinds are `note`, `content`,
`conversation`, `lesson_completed`, and `exercise_cancelled`. Events need text
or nonempty JSON `data`; conversations use `actor: user` or `assistant`. Cancel an
exercise only under the learner's choice, linking it with `reply_to`.

Use `next_lesson_id` only for lesson completion. `next_review_at` is timezone-aware.
Omitting optional next-action/review fields preserves them; explicit null clears
them where supported.

History filters: `lesson_id`, `kind`, `query` (up to 500 characters),
`before_revision`, and `limit` (1–100). Results are newest first with
`items` and `next_before_revision`; activities include the original prompt and linked
`replies`. If curriculum is withdrawn, read retained private history and report
unavailable material without silently changing editions.
