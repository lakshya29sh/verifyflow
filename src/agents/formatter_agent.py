from langchain_ollama import ChatOllama

from src.schemas import PipelineState

# Cheaper/faster model - formatting is low-stakes since facts are already
# locked in by the time we get here, so this doesn't need the strongest model.
llm = ChatOllama(model="llama3.1:8b", temperature=0.6, num_ctx=8192)

PLATFORM_PROMPTS = {
    "twitter": (
        "Rewrite this article as a punchy X/Twitter thread (6-9 tweets, "
        "numbered, each under 280 characters). Keep every factual claim "
        "exactly as written - do not add new claims or numbers.\n\n"
        "Article:\n{body}"
    ),
    "linkedin": (
        "Rewrite this article as a LinkedIn post (250-400 words, "
        "professional but personable tone, one clear takeaway, no hashtag "
        "spam). Keep every factual claim exactly as written.\n\n"
        "Article:\n{body}"
    ),
    "blog_seo": (
        "Reformat this article for a blog: write an SEO meta description "
        "(under 160 characters) and a URL slug suggestion, then the full "
        "article with H2 subheadings. Keep every factual claim exactly as "
        "written.\n\nArticle:\n{body}"
    ),
    "video_script": (
        "Turn this article into a 60-second short-form video script: a "
        "3-second hook, 3 beats, and a call to action. Keep every factual "
        "claim exactly as written.\n\nArticle:\n{body}"
    ),
}

PLATFORMS = list(PLATFORM_PROMPTS.keys())


def make_formatter_node(platform: str):
    """Returns a LangGraph node function for the given platform. Each
    platform gets its own node so they can run as parallel branches in the
    graph instead of one agent looping over platforms sequentially.
    """
    prompt_template = PLATFORM_PROMPTS[platform]

    def node(state: PipelineState) -> dict:
        response = llm.invoke(prompt_template.format(body=state.edited_body))
        return {"platform_outputs": {platform: response.content}}

    node.__name__ = f"format_{platform}"
    return node
