import re

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be",
    "been", "being", "and", "or", "but", "of", "to",
    "in", "on", "at", "for", "with", "by", "from",
    "this", "that", "it", "as", "can", "could", "will",
    "would", "should", "has", "have", "had"
}

# Contractions ending in n't are normalized to a separate "not" token in
# get_words(), so negation is handled consistently for "not", "can't", etc.
NEGATION_WORDS = {"not", "no", "never", "without"}
TOKEN_PATTERN = re.compile(
    r"₹\s*\d+(?:,\d{3})*(?:\.\d+)?|"
    r"\d+(?:,\d{3})*(?:\.\d+)?|"
    r"[a-z]+(?:['’][a-z]+)?",
    re.IGNORECASE,
)

def split_sentences(text):
    """Split on sentence punctuation, including punctuation before quotes."""
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])[\"'’”)}\]]*\s+", text.strip())
        if sentence.strip()
    ]


def get_words(text):
    """Return normalized, unique word and number tokens."""
    words = set()
    for token in TOKEN_PATTERN.findall(text.lower()):
        token = token.replace("’", "'")
        if token == "cannot":
            words.update({"can", "not"})
        elif token == "can't":
            words.update({"can", "not"})
        elif token == "won't":
            words.update({"will", "not"})
        if token.endswith("n't"):
            # Preserve the base word and add an explicit negation token.
            if token not in {"can't", "won't"}:
                words.add(token[:-3])
            words.add("not")
        elif token not in {"cannot", "can't", "won't"}:
            words.add(token)
    return words - STOP_WORDS


def _result(claim, verdict, matched_sentence, matched_words, score, explanation):
    """Build the same public result shape for every verdict and input case."""
    return {
        "claim": claim,
        "verdict": verdict,
        "matched_sentence": matched_sentence,
        "matched_words": sorted(matched_words),
        "score": round(score, 2),
        "explanation": explanation,
    }


def check_claim(claim, reference):
    claim_words = get_words(claim)
    reference_sentences = split_sentences(reference)
    
    if not reference.strip():
        return _result(
            claim, "not_supported", None, set(), 0.0,
            "The reference document is empty, so it provides no evidence.",
        )
    
    if not claim_words:
        return _result(
            claim, "in_between", None, set(), 0.0,
            "The claim contains no evaluable words after tokenization.",
        )
    
    best_sentence = None
    best_matches = set()
    best_score = 0.0
    
    for sentence in reference_sentences:
        reference_words = get_words(sentence)
        matches = claim_words & reference_words
        score = len(matches) / len(claim_words)
        
        if score > best_score:
            best_score = score
            best_sentence = sentence
            best_matches = matches
    
    claim_negation = claim_words & NEGATION_WORDS
    reference_words = get_words(best_sentence) if best_sentence else set()
    reference_negation = reference_words & NEGATION_WORDS
    
    # Only call this a negation conflict when the claim and evidence share a
    # substantial amount of non-negation content. This avoids treating any
    # sentence containing "no" as a contradiction of an unrelated claim.
    claim_content = claim_words - NEGATION_WORDS
    reference_content = reference_words - NEGATION_WORDS
    shared_content = claim_content & reference_content
    content_overlap = len(shared_content) / len(claim_content) if claim_content else 0.0
    negation_conflict = (
        bool(claim_negation) != bool(reference_negation)
        and len(shared_content) >= 2
        and content_overlap >= 0.5
    )
    
    if negation_conflict:
        verdict = "not_supported"
        explanation = "The claim's negation differs from the closely matching reference evidence."
    elif best_score >= 0.75:
        verdict = "supported"
        explanation = "The reference has strong word overlap with this claim; this is not proof of entailment."
    elif best_score >= 0.30:
        verdict = "in_between"
        explanation = "The reference has partial word overlap with this claim."
    else:
        verdict = "not_supported"
        explanation = "The reference does not provide enough word overlap for this claim."
    
    return _result(
        claim, verdict, best_sentence, best_matches, best_score, explanation
    )


def check_answer(reference, answer):
    """Check each sentence in an answer; an empty answer returns no claims."""
    return [check_claim(claim, reference) for claim in split_sentences(answer)]
