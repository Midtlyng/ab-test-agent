"""Verified A/B-test agent: library code.

Modules
- datagen: generated experiments with a known true effect (test bed).
- reference_analyst: a scripted analyst with fault injection (test bed only).
- verifiers/: the six deterministic checks and the verdict rule.
- mutations: the seeded mistakes (see seeded_mistakes.md).

Run things through the numbered scripts in src/ (uv run python src/NN_name.py).
"""


def main() -> None:
    print("my-analysis: run the numbered scripts in src/, for example "
          "`uv run python src/05_mutation_test.py --help`.")
