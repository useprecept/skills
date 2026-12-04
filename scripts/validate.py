"""Validate the unified Precept skill and optionally read a live public course catalog."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("precept",)
WORKFLOWS = ("discovery", "authoring", "learning")
LESSON_ID = re.compile(r"[a-z][a-z0-9-]{0,63}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive(value):
    return type(value) is int and value > 0


def outline(value):
    require(
        positive(value["id"]) and positive(value["version_id"]),
        "Invalid course/edition identity",
    )
    require(isinstance(value["title"], str) and value["title"].strip(), "Missing title")
    require(
        isinstance(value["objective"], str) and value["objective"].strip(),
        "Missing objective",
    )
    lessons = value["lessons"]
    require(isinstance(lessons, list) and 0 < len(lessons) <= 200, "Missing lessons")
    ids = []
    for lesson in lessons:
        require(
            isinstance(lesson["id"], str) and LESSON_ID.fullmatch(lesson["id"]),
            "Invalid lesson ID",
        )
        ids.append(lesson["id"])
        for key in ("title", "objective", "completion_criteria"):
            require(
                isinstance(lesson[key], str) and lesson[key].strip(),
                "Incomplete lesson",
            )
        require(
            lesson["completion_mode"] in ("once", "recurring"),
            "Invalid completion mode",
        )
    require(len(set(ids)) == len(ids), "Duplicate lessons")


def search(value):
    require(
        positive(value["page"]) and type(value["has_more"]) is bool,
        "Invalid search page",
    )
    require(isinstance(value["items"], list), "Invalid search items")
    for item in value["items"]:
        require(
            positive(item["id"]) and positive(item["version_id"]),
            "Invalid search identity",
        )
        require(
            isinstance(item["title"], str) and item["title"].strip(),
            "Missing search title",
        )


def resume(value):
    require(type(value["material_available"]) is bool, "Invalid material availability")
    if value["material_available"]:
        outline(value["course"])
    state = value["progress"]
    if state is None:
        require(
            value["status"] == "not_started" and value["open_activity"] is None,
            "Invalid first start",
        )
        return
    require(
        positive(state["course_id"]) and state["course_id"] == value["course"]["id"],
        "Wrong course progress",
    )
    require(state["course_version_id"] == value["course"]["version_id"], "Unpinned progress")
    require(
        type(state["revision"]) is int and state["revision"] >= 0,
        "Invalid checkpoint revision",
    )
    if value["open_activity"]:
        exercise = value["open_activity"]["exercise"]
        require(
            positive(exercise["id"]) and exercise["kind"] == "exercise",
            "Invalid open exercise",
        )
        require(state["open_activity_id"] == exercise["id"], "Wrong open exercise")
        require(exercise["revision"] <= state["revision"], "Exercise newer than checkpoint")
        submission = value["open_activity"].get("submission")
        if submission:
            require(
                submission["kind"] == "submission" and submission["reply_to"] == exercise["id"],
                "Wrong submission link",
            )
            require(
                submission["lesson_id"] == exercise["lesson_id"],
                "Cross-lesson submission",
            )


def practice(value):
    require(
        type(value["expected_revision"]) is int and value["expected_revision"] >= 0,
        "Invalid revision",
    )
    require(
        isinstance(value["idempotency_key"], str) and 0 < len(value["idempotency_key"].strip()) <= 200,
        "Missing retry key",
    )
    require(
        not {"owner_id", "user_id", "learner_id"}.intersection(value),
        "Caller-supplied identity",
    )
    event = value["event"]
    require(LESSON_ID.fullmatch(event["lesson_id"]), "Invalid event lesson")
    require(
        event["kind"]
        in (
            "exercise",
            "submission",
            "feedback",
            "note",
            "content",
            "conversation",
            "lesson_completed",
            "exercise_cancelled",
        ),
        "Unknown event kind",
    )
    require(bool(event.get("content")) or bool(event.get("data")), "Empty event")
    if event["kind"] in ("submission", "feedback", "exercise_cancelled"):
        require(positive(event.get("reply_to")), "Missing reply link")


def documents():
    for name in SKILLS:
        folder = ROOT / "skills" / name
        text = (folder / "SKILL.md").read_text()
        match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        require(match is not None, f"Missing frontmatter: {name}")
        metadata = yaml.safe_load(match[1])
        require(metadata["name"] == name, "Skill name/directory mismatch")
        require(
            0 < len(metadata["description"]) <= 1024 and len(text.splitlines()) < 500,
            "Invalid skill size",
        )
        require(metadata["license"] == "MIT", "License mismatch")
        ui = yaml.safe_load((folder / "agents/openai.yaml").read_text())
        require(f"${name}" in ui["interface"]["default_prompt"], "Wrong invocation name")
        require(
            25 <= len(ui["interface"]["short_description"]) <= 64,
            "Invalid UI description",
        )
        require(
            ui.get("policy", {}).get("allow_implicit_invocation", True),
            "Unexpected explicit-only policy",
        )
        for path in folder.rglob("*.md"):
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text()):
                if "://" in target or target.startswith("#"):
                    continue
                destination = (path.parent / target.split("#")[0]).resolve()
                require(
                    destination.is_relative_to(folder) and destination.is_file(),
                    f"Nonlocal/broken skill reference: {target}",
                )
    discovered = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
    require(discovered == set(SKILLS), "Unexpected active skill packages")
    for path in [ROOT / "README.md", *list((ROOT / "skills").rglob("*.md"))]:
        for language, content in re.findall(r"```(json|yaml)\n(.*?)\n```", path.read_text(), re.DOTALL):
            json.loads(content) if language == "json" else yaml.safe_load(content)
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text()):
            if "://" not in target and not target.startswith("#"):
                require(
                    (path.parent / target.split("#")[0]).is_file(),
                    f"Broken link: {target}",
                )


def offline():
    documents()
    fixtures = json.loads((ROOT / "evals/fixtures/courses.json").read_text())
    validators = {
        "outline": outline,
        "search": search,
        "resume": resume,
        "practice": practice,
    }
    for fixture in fixtures:
        try:
            validators[fixture["kind"]](fixture["data"])
        except (ValueError, KeyError, TypeError):
            require(not fixture["valid"], f"Valid fixture rejected: {fixture['id']}")
        else:
            require(fixture["valid"], f"Invalid fixture accepted: {fixture['id']}")
    cases = json.loads((ROOT / "evals/course_cases.json").read_text())
    require(len({case["id"] for case in cases}) == len(cases), "Duplicate cases")
    for case in cases:
        require(
            case["skill"] in SKILLS
            and case["workflow"] in WORKFLOWS
            and case["prompt"]
            and case["expectations"]
            and case["critical_failures"],
            "Incomplete scenario",
        )
    require(
        {case["workflow"] for case in cases} == set(WORKFLOWS),
        "Missing workflow scenarios",
    )
    print(
        f"Validated {len(SKILLS)} skill, {len(fixtures)} course contract fixtures, and {len(cases)} scenario definitions. Agent behavior is unmeasured."
    )


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


def live(api_base, allow_empty):
    base = urlsplit(api_base)
    require(
        bool(base.hostname)
        and base.scheme in ("https", "http")
        and not base.username
        and not base.password
        and not base.query
        and not base.fragment,
        "Invalid API URL",
    )
    require(base.path.rstrip("/").endswith("/api"), "API base must end in /api")
    require(
        base.scheme == "https" or base.hostname in ("localhost", "127.0.0.1", "::1"),
        "Plain HTTP requires loopback",
    )
    opener = build_opener(NoRedirect)

    def get(path):
        with opener.open(
            Request(api_base.rstrip("/") + path, headers={"Accept": "application/json"}),
            timeout=20,
        ) as response:
            require(
                response.headers.get_content_type() == "application/json",
                "Expected JSON",
            )
            raw = response.read(1048577)
            require(len(raw) <= 1048576, "Response exceeds 1 MiB")
            return json.loads(raw)

    result = get("/courses?page_size=5")
    search(result)
    if not result["items"]:
        require(
            allow_empty,
            "Catalog empty; material checks unavailable. Use --allow-empty for search-only verification.",
        )
        print("Live search passed. SKIPPED: public outline/lesson checks (empty catalog).")
        return
    selected = result["items"][0]
    value = get(f"/courses/{selected['id']}/versions/{selected['version_id']}")
    outline(value)
    require(
        value["id"] == selected["id"] and value["version_id"] == selected["version_id"],
        "Edition changed",
    )
    lesson = get(f"/courses/{value['id']}/versions/{value['version_id']}/lessons/{value['lessons'][0]['id']}")
    require(
        lesson["course_id"] == value["id"]
        and lesson["version_id"] == value["version_id"]
        and lesson["id"] == value["lessons"][0]["id"]
        and lesson["content"],
        "Lesson identity/content mismatch",
    )
    print(
        "Live public search, pinned outline, and lesson passed. Private OAuth operations were not exercised."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-api")
    parser.add_argument("--allow-empty", action="store_true")
    args = parser.parse_args()
    if args.allow_empty and not args.live_api:
        parser.error("--allow-empty requires --live-api")
    try:
        offline()
        if args.live_api:
            live(args.live_api, args.allow_empty)
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
