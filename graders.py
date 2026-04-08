"""Grading utilities for SupportDeskEnv."""

from env.models import Action, Reward


def grade_response(response: str, expected_keywords: list[str]) -> float:
    """Return deterministic score in [0.0, 1.0] for a support response."""
    cleaned_response = response.strip().lower()
    if not cleaned_response:
        return 0.0

    response_tokens = cleaned_response.split()
    response_word_count = len(response_tokens)
    response_token_set = set(response_tokens)
    normalized_keywords = [keyword.strip().lower() for keyword in expected_keywords if keyword.strip()]

    # Keyword coverage and partial matches drive most of the score.
    if not normalized_keywords:
        keyword_component = 0.5
        partial_component = 0.0
    else:
        full_matches = 0
        partial_match_total = 0.0

        for keyword in normalized_keywords:
            keyword_tokens = keyword.split()
            if keyword in cleaned_response:
                full_matches += 1
                continue

            overlap = sum(1 for token in keyword_tokens if token in response_token_set)
            if overlap > 0:
                partial_match_total += overlap / len(keyword_tokens)

        total_keywords = len(normalized_keywords)
        keyword_component = full_matches / total_keywords
        partial_component = min(1.0, partial_match_total / total_keywords)

    # Reward meaningful length without over-rewarding verbosity.
    if response_word_count < 5:
        length_component = 0.0
        short_penalty = 0.25
    elif response_word_count < 12:
        length_component = 0.05
        short_penalty = 0.0
    else:
        length_component = 0.10
        short_penalty = 0.0

    raw_score = (0.65 * keyword_component) + (0.20 * partial_component) + length_component - short_penalty
    final_score = max(0.0, min(1.0, raw_score))
    return round(final_score, 4)


def compute_reward(response: str, expected_keywords: list[str], previous_response: str = "") -> Reward:
    """Combine keyword, tone, structure, and penalty signals into final reward."""
    cleaned_response = response.strip()
    normalized_response = cleaned_response.lower()
    score = grade_response(cleaned_response, expected_keywords)
    feedback_parts: list[str] = []

    # Tone signal: reward polite language.
    tone_keywords = ("sorry", "thank you", "thanks", "appreciate", "please")
    tone_hits = sum(1 for token in tone_keywords if token in normalized_response)
    tone_score = min(0.1, 0.05 * tone_hits)
    score += tone_score
    if tone_score > 0:
        feedback_parts.append("polite tone detected")

    # Structure signal: reward clear next steps/explanation.
    structure_markers = ("first", "next", "then", "1.", "2.", "because", "we will", "steps")
    structure_hits = sum(1 for marker in structure_markers if marker in normalized_response)
    structure_score = min(0.1, 0.04 * structure_hits)
    score += structure_score
    if structure_score > 0:
        feedback_parts.append("clear structure")

    # Relevance penalty when expected keywords are mostly absent.
    normalized_keywords = [keyword.strip().lower() for keyword in expected_keywords if keyword.strip()]
    if normalized_keywords:
        relevance_hits = sum(1 for keyword in normalized_keywords if keyword in normalized_response)
        relevance_ratio = relevance_hits / len(normalized_keywords)
        if relevance_ratio < 0.2:
            score -= 0.2
            feedback_parts.append("irrelevant response penalty")

    # Repeated response penalty.
    if previous_response.strip() and normalized_response == previous_response.strip().lower():
        score -= 0.2
        feedback_parts.append("repeated response penalty")

    score = round(max(0.0, min(1.0, score)), 4)
    quality_feedback = feedback_for_score(score)
    if feedback_parts:
        return Reward(score=score, feedback=f"{quality_feedback}. " + ", ".join(feedback_parts))
    return Reward(score=score, feedback=quality_feedback)


def feedback_for_score(score: float) -> str:
    """Map deterministic score to a stable qualitative feedback label."""
    if score >= 0.75:
        return "Good response"
    if score >= 0.4:
        return "Partially correct"
    return "Poor response"


def grade_step(action: Action, expected_keywords: list[str] | None = None) -> Reward:
    """Create a Reward object from action text and expected keywords."""
    return compute_reward(action.response, expected_keywords or [])
