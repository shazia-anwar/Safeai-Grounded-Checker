# SafeAI Grounded Checker

A Python-based tool that checks whether claims in an AI-generated answer are supported by a reference document.

## Features

- Splits AI-generated answers into individual claims.
- Compares claims with sentences from a reference document.
- Classifies claims as supported, not supported, or in-between.
- Displays matching evidence and an explanation.
- Supports command-line and JSON output.
- Includes examples and automated tests.

## Project Structure

```text
SafeAI Grounded Checker/
│
├── grounded_checker/
│   ├── checker.py
│   └── cli.py
│
├── examples/
│   ├── policy.txt
│   └── run_examples.py
│
├── tests/
│   └── test_checker.py
│
├── .gitignore
└── README.md
```

## Requirements

- Python 3.9 or later
- No external Python packages required

## Run the Examples

From the project root directory:

```bash
python examples/run_examples.py
```

## Run the Tests

```bash
python -m unittest discover -s tests -v
```

## Check an AI Answer

```bash
python grounded_checker/cli.py --reference examples/policy.txt --answer "Orders above ₹500 qualify for free delivery."
```

## JSON Output

```bash
python grounded_checker/cli.py --reference examples/policy.txt --answer "Orders above ₹500 qualify for free delivery." --json
```

## How It Works

The checker splits the answer into sentences and treats each sentence as a claim. It tokenizes English words and numeric values (including rupee amounts, comma-grouped numbers, and decimals), lowercases words, and removes a small fixed list of common words. Contractions ending in `n't` are represented with an explicit `not` token. Tokens are compared as sets, so repeated words do not affect a score.

For each claim, the checker compares its remaining unique tokens with each reference sentence and keeps the sentence with the largest overlap. The score is the number of shared tokens divided by the number of unique claim tokens. It classifies that best score as follows:

- **Supported:** score is at least `0.75`.
- **In-between:** score is at least `0.30` and below `0.75`.
- **Not supported:** score is below `0.30`, or a close content match has different negation. A missing/blank reference is always not supported.

Negation handling is a small heuristic: it only flags a conflict when the claim and its best matching reference sentence differ in whether they contain a negation token and share at least two non-negation tokens, with at least half of the claim's non-negation tokens present. Empty or stopword-only claims are returned as in-between with a zero score because there are no useful tokens to compare. An empty answer returns an empty list because it contains no claims.

Every claim result has the same fields: `claim`, `verdict`, `matched_sentence`, `matched_words`, `score`, and `explanation`. If no sentence matches, the evidence is `null`/`None` and `matched_words` is empty.

## Limitations

This is a lightweight standard-library prototype, not a semantic entailment system. Word overlap can miss paraphrases and context, and can rate a claim highly even when word order, relationships, or an extra detail changes its meaning. Negation detection does not understand scope or grammar. Sentence splitting and tokenization are intentionally simple and primarily suited to English prose. A **supported** verdict means only that the overlap threshold was met; it does not prove that a claim is true or fully supported.

## Future Improvements

- Semantic similarity using embeddings.
- More reliable handling of negation, scope, and contradictions.
- More robust claim extraction.
- Improved evidence matching.
