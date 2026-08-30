"""Deterministic, non-LLM checks that run right before publish.

Keep this fast and dependency-free on purpose - it's the last line of
defense and shouldn't depend on another model call that could itself fail
or hallucinate. Add your own brand-specific rules here.
"""

BANNED_PHRASES = [
    "guaranteed results",
    "miracle cure",
    "insider secret",
    "get rich quick",
]

MAX_LENGTHS = {
    "twitter": 2500,
    "linkedin": 3000,
    "blog_seo": 10000,
    "video_script": 2000,
}


def check_content(platform: str, content: str) -> list[str]:
    issues = []
    lowered = content.lower()

    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            issues.append(f"Contains banned phrase: '{phrase}'")

    max_len = MAX_LENGTHS.get(platform)
    if max_len and len(content) > max_len:
        issues.append(f"Exceeds max length for {platform}: {len(content)} > {max_len} chars")

    if not content.strip():
        issues.append("Content is empty")

    return issues
