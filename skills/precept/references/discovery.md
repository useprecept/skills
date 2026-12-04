# Find a course

Follow the [connection guide](connection.md).

For a new goal, search public courses with a short subject query. Keep private
notes out of searches. Start with a small page and read promising outlines.
Compare objectives and lessons, then show the title, author, course/version IDs,
and fit. Search supports text and pagination; assess language and level from the
material. Do not invent filters or courses.

For a saved course, resolve its full title in the user's library. Resolve returns
`status` (`found`, `ambiguous`, `not_found`) and `matches`. Ask which match to use
when ambiguous. If missing, offer a library search without substituting a public
course. Unpublished drafts use [authoring](authoring.md) lookup.

Searching does not enroll. When the user chooses to start or continue, follow
[learning](learning.md), retaining the selected course and edition.

## Tools and HTTP

HTTP paths are relative to `/api`.

| MCP | HTTP |
| --- | --- |
| `search_courses(query, page=1, page_size=20)` | `GET /courses?query=...&page=1&page_size=20` |
| `get_course_outline(course_id, version_id?)` | `GET /courses/{id}` or `/courses/{id}/versions/{version}` |
| `get_lesson(course_id, version_id, lesson_id)` | `GET /courses/{id}/versions/{version}/lessons/{lesson}` |
| `resolve_my_course(name)` | `GET /me/courses/resolve?name=...` |
| `list_my_courses(page=1, page_size=20)` | `GET /me/courses?page=1&page_size=20` |

Search returns `items`, `page`, `has_more`. Items include `id`, `version_id`,
`title`, `objective`, `author`, and `lesson_count`. Queries allow 500 characters;
page sizes are 1–50. Encode query values.

Outlines contain ordered lesson metadata without content. Fetch lesson content
as needed, checking returned course/version IDs against the selected edition.
