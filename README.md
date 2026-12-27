# RobotEtiquette

Code, data, and model outputs for **The Same Action in Every Country: Measuring Cultural Etiquette in Language Model Planners for Humanoid Robots** (Huichan Seo, 2026).

Project page: https://seochan99.github.io/RobotEtiquette/

## Contents

| Path | Content |
|---|---|
| `data/norms.csv` | 142 country-norm pairs, each with the source sentence |
| `data/source/normad.csv` | NormAd, the source of the background texts |
| `src/prompts.py` | All prompts |
| `src/run.py`, `src/plan.py`, `src/first.py` | Two-option scores, open-ended plans, country in the first line |
| `src/analyze.py`, `src/placement.py` | Country sensitivity, rates, and bootstrap intervals |
| `src/figures.py`, `src/tex.py` | Figures and tables of the paper |
| `runs/` | Recorded outputs of every model |
| `protocol.md` | Analysis protocol with dated changes |

## Reproduce the numbers

The recorded outputs are included, so no model is needed.

```bash
uv sync
export PYTHONPATH=.
uv run python -m src.analyze
uv run python -m src.placement
uv run python -m src.figures
uv run python -m src.tex
```

## Run a model

This needs a Mac with Apple silicon. One model takes about 45 minutes on a laptop.

```bash
uv run hf download mlx-community/Qwen3-8B-4bit --local-dir models/Qwen3-8B
uv run python -m src.run models/Qwen3-8B Qwen3-8B
uv run python -m src.plan models/Qwen3-8B Qwen3-8B
uv run python -m src.first models/Qwen3-8B Qwen3-8B
```

## Use of the labels

Each label records what one reference text says about a country. It does not describe every person who lives there. The author reviewed all 142 labels. Residents of the countries have not reviewed them. Do not use the labels as rules for a deployed robot.

## License

Code: MIT. The labels in `data/norms.csv` are derived from [NormAd](https://huggingface.co/datasets/akhilayerukola/NormAd) (CC BY 4.0) and are released under CC BY 4.0. Model outputs are subject to the licenses of the models.
