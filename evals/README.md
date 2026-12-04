# Validation

Run `make check` from the repository root.

It checks Python lint/formatting, the skill package, links, examples, 21 contract fixtures, and 24
workflow scenarios. It does not run an agent.

For a behavior evaluation, use a fresh agent session and a test account. Give
it a scenario from `course_cases.json`, replacing bracketed placeholders with
matching test values. Then check calls and saved results.
Keep credentials out of logs. Record observed results in [RESULTS.md](RESULTS.md).
