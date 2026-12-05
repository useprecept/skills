# Connect to Precept

Use the user's chosen service. Prefer a matching MCP connection. An explicit API
base selects HTTP unless the user requests matching MCP. For HTTP, use the
request's base, then trusted configuration or `PRECEPT_API_URL`, then
`https://precept.page/api`. Do not switch services after failure or reinterpret
an HTTP override as MCP configuration. A hosted agent's localhost is separate.

Use an absolute `/api` base without credentials, query, or fragment. Require
HTTPS except for explicitly configured loopback HTTP. Send credentials only to
that origin; do not follow cross-origin redirects or dump the environment.

Public discovery needs no account. Private access uses host-managed Precept
OAuth, linked to the website's GitHub account. Check identity with `get_account`
or `GET /auth/account`. Never ask for a token pasted into chat.

| Task | Scopes |
| --- | --- |
| Check account | `account:read` |
| Read own courses/drafts | `courses:read` |
| Edit drafts/context | `courses:write` |
| Publish or submit | `courses:publish` |
| Read checkpoints/library | `courses:read progress:read` |
| Read history | `progress:read` |
| Enroll | `courses:read progress:write` |
| Save practice | `progress:write` |

New registrations request all six permissions above by default, with explicit
consent. Clients can request narrower access. Existing registrations and grants
do not expand when the skill updates; an old account-only connection needs fresh
client registration and consent. Recreate the MCP connection if reconnecting
reuses that registration.

If granted scopes stay unchanged after approval, stop repeating permission
prompts. Use `get_account` to report granted and required scopes, then explain
that the host must register the connection again or adjust its scope request.
Let the client manage and serialize token refreshes. Respect read-only access.

For HTTP errors: 401 needs connection, 403 needs scopes, 404 means unavailable,
409 needs a fresh read and reconciliation, and 422 means invalid input.
MCP uses `mcp/www_authenticate` for OAuth and `status`/`detail` for domain errors.
Report failures without inventing successful writes.
