# TurkMorfBench

Turkish morphology benchmark: given a stem, the model chooses the correctly inflected or derived form among
distractors that each break one named rule (vowel harmony, consonant alternation, buffer consonants, suffix order…).
This task runs the 1,836-item core set in 14 buckets, with real and nonce stems.

- Homepage: https://github.com/ecloudtechnology/turkmorfbench
- Data: https://huggingface.co/datasets/ecloudtech/TurkMorfBench (CC BY 4.0)

## Run

```bash
git clone https://github.com/ecloudtechnology/turkmorfbench && cd turkmorfbench
pip install "lm_eval[hf]==0.4.13" turkmorfbench
lm_eval run --model hf --model_args pretrained=org/model,dtype=float32 \
  --tasks turkmorfbench --include_path lm_eval_gorevi --log_samples --output_path out/
```

Leave `add_bos_token` unset: the harness then follows the tokenizer's default, as the reference scorer does. Large
models can be run with `dtype=bfloat16`; state the dtype in the submission.

## Scoring

Prompt: `Kelime: {stem}\nÇekimli biçim:` followed by a space and the candidate. Each candidate's log-likelihood is
divided by its length in **characters**. The harness's built-in `acc_norm` divides by UTF-8 **bytes**, where ç, ğ, ı,
ö, ş, ü count twice, so candidates would be normalised differently depending on which letters they contain.
`utils.py` therefore computes the metric itself. Few-shot is not part of the protocol.

The harness reports an item-level standard error. Items sharing a phonological cell are not independent; the
leaderboard uses clustered bootstrap intervals. To get them, copy the logged samples file to
`submission/cikti.jsonl` and run `turkmorfbench dogrula submission/` (see
[GONDERIM.md](https://github.com/ecloudtechnology/turkmorfbench/blob/main/GONDERIM.md)).

## Equivalence with the reference scorer

float32, lm_eval 0.4.13:

| model | tokenizer | reference | harness | items with a different choice |
|---|---|---|---|---|
| Qwen/Qwen3-0.6B | BPE, no BOS | 61.49% | 61.49% | 0 / 1,836 |
| JackFram/llama-68m | SentencePiece, BOS | 40.31% | 40.31% | 0 / 1,836 |

Where the tokenizer emits the space before the candidate as its own token (101 and 219 items), the harness counts
that token as part of the candidate and the reference scorer does not. Scores then differ slightly; no choice changed
in either model. Details:
[esdegerlik.json](https://github.com/ecloudtechnology/turkmorfbench/blob/main/lm_eval_gorevi/esdegerlik.json); reproduce from the repository root with
`python lm_eval_gorevi/esdegerlik.py <model> [device]`.

## Citation

```bibtex
@software{turkmorfbench2026,
  title  = {TurkMorfBench: A Diagnostic Morphology Benchmark for Turkish Language Models},
  author = {{eCloud Tech.}},
  year   = {2026},
  url    = {https://github.com/ecloudtechnology/turkmorfbench}
}
```
