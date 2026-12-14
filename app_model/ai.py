"""ai.py - Week 12: ask an AI model questions about your own data."""

from openai import OpenAI, OpenAIError

# ---- Settings ----
AI_PROVIDER = "groq"  # "groq" or "openai"
AI_SETTINGS = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-20b"},
    "openai": {"base_url": None, "model": "gpt-4o-mini"},
}

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)

def build_data_summary(df):
    """Turn a DataFrame into short text so the AI can see it."""
    if df is None or df.empty:
        return "The dataset is empty."
    lines = []
    lines.append(f"Rows: {len(df)}, Columns: {len(df.columns)}")
    lines.append(f"Columns: {', '.join(str(c) for c in df.columns)}")
    # numeric summary
    try:
        desc = df.describe(include="all").to_string()
        lines.append("Summary statistics:\n" + desc)
    except Exception:
        pass
    # first few rows, truncated so prompt stays small
    lines.append("First 5 rows:\n" + df.head(5).to_string(index=False))
    return "\n".join(lines)

def make_client(api_key):
    """Create a client for the configured provider."""
    settings = AI_SETTINGS[AI_PROVIDER]
    if settings["base_url"]:
        return OpenAI(base_url=settings["base_url"], api_key=api_key)
    return OpenAI(api_key=api_key)

def ask_ai(question, df, api_key, history=None, client=None):
    """Ask the AI about the data. Returns a string answer."""
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content