"""Optional: seed the vector store with a few of your own past posts so the
writer agent can match your voice. Run once:

    python -m examples.seed_brand_voice
"""
from src.tools.vector_store import add_reference_posts

SAMPLE_POSTS = [
    {
        "id": "post-1",
        "title": "Why we switched our onboarding flow",
        "content": (
            "Replace this with a real past post of yours. The writer agent "
            "embeds these and pulls the most relevant ones as style "
            "examples before drafting new content, so the more "
            "representative examples you add here, the more consistent "
            "the voice will be."
        ),
    },
]

if __name__ == "__main__":
    add_reference_posts(SAMPLE_POSTS)
    print(f"Added {len(SAMPLE_POSTS)} reference post(s) to the vector store.")
