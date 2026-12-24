import re

STOP_WORDS = {
    "a",
    "about",
    "am",
    "and",
    "are",
    "do",
    "everything",
    "for",
    "give",
    "i",
    "is",
    "me",
    "my",
    "of",
    "please",
    "tell",
    "the",
    "what",
    "who",
    "you",
}


def answer_profile_question(question: str, facts: list[str]) -> str:
    if not facts:
        return "No profile information has been added yet. Add details in the admin panel."

    normalized_question = question.casefold()
    query_terms = set(re.findall(r"\w+", normalized_question))
    asks_for_summary = any(
        phrase in normalized_question
        for phrase in (
            "everything",
            "all about me",
            "my profile",
            "my information",
            "my details",
            "my info",
            "tell me about myself",
            "who am i",
            "what do you know",
        )
    ) or (
        bool({"all", "everything"} & query_terms)
        and bool({"details", "facts", "info", "information"} & query_terms)
    )
    if asks_for_summary:
        return "Here's the information in your profile workbook:\n\n" + "\n".join(
            f"- {fact}" for fact in facts
        )

    query_terms -= STOP_WORDS
    fact_tokens = [(fact, set(re.findall(r"\w+", fact.casefold()))) for fact in facts]
    ranked_facts = sorted(
        (
            (sum(term in tokens for term in query_terms), fact)
            for fact, tokens in fact_tokens
        ),
        key=lambda result: result[0],
        reverse=True,
    )
    matches = [fact for score, fact in ranked_facts if score]
    if not matches:
        return (
            "I couldn't find that detail in your profile workbook. Try asking about a "
            "specific field, or ask me to tell you everything in your profile."
        )
    return "From your profile:\n\n" + "\n".join(f"- {fact}" for fact in matches[:5])
