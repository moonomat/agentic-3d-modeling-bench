# Results

Agent: Claude Code with Claude Opus 5.6 at high effort. 9 objects, 3 runs per tool and object, at most 30 minutes per run.

Runs: `20261223-072450`, `20261223-195611`, `20261224-075423`

Versions: Claude Code 2.1.354, Blender 4.5.18, moon CLI 0.1.0 build 6ce32dff2b49dd9a, three.js 0.187.0, Node.js v22.24.0, Python 3.13.5, NumPy 2.5.5, Pillow 13.0.0, Chrome 159.0.8154.112.

| Tool | Delivered | Shape: F-score at 0.25 % | Visual: judge score 0–4 | Time | Cost |
|---|---|---|---|---|---|
| Blender | 27/27 | **0.81** (0.79–0.83) | 3.34 (3.31–3.37) | 112 min | $23.54 |
| moon CLI | 27/27 | **0.82** (0.82–0.83) | 3.33 (3.29–3.36) | 116 min | $28.18 |
| three.js | 27/27 | **0.83** (0.82–0.83) | 3.33 (3.29–3.36) | 99 min | $26.17 |

Scores: the mean over the 9 objects, each object counted once with the mean of its runs. In brackets a 95 % interval from the variation between runs: each object's runs resampled 10,000 times (bootstrap). With few runs per object it is a rough guide. Bold: on par with the best tool on shape, within 0.05 F-score of its mean. Time and cost: agent time, and cost at API prices, of one run of each of the 9 objects, with the mean of the runs of each object.

## Per object

Mean over the runs of each tool and object, with the lowest and the highest run in brackets.

| Object | Tool | Delivered | F-score at 0.25 % | F-score at 1 % | Judge score | Time | Cost |
|---|---|---|---|---|---|---|---|
| cabinet | Blender | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.50 (3.50–3.50) | 1 min | $0.57 |
| cabinet | moon CLI | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.56 (3.50–3.58) | 2 min | $0.83 |
| cabinet | three.js | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.22 (3.12–3.33) | 1 min | $0.63 |
| peek-connector | Blender | 3/3 | 0.96 (0.88–1.00) | 1.00 (1.00–1.00) | 3.46 (3.38–3.50) | 4 min | $1.17 |
| peek-connector | moon CLI | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.61 (3.33–3.75) | 5 min | $1.39 |
| peek-connector | three.js | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.46 (3.42–3.50) | 4 min | $1.09 |
| villa | Blender | 3/3 | 0.92 (0.88–0.95) | 0.99 (0.99–0.99) | 2.82 (2.79–2.83) | 11 min | $2.74 |
| villa | moon CLI | 3/3 | 0.89 (0.84–0.93) | 0.99 (0.98–0.99) | 2.75 (2.67–2.83) | 11 min | $3.52 |
| villa | three.js | 3/3 | 0.90 (0.84–0.93) | 0.99 (0.99–0.99) | 2.79 (2.71–2.88) | 9 min | $3.12 |
| alternator-housing | Blender | 3/3 | 0.97 (0.97–0.98) | 1.00 (1.00–1.00) | 3.33 (3.29–3.38) | 21 min | $4.56 |
| alternator-housing | moon CLI | 3/3 | 0.95 (0.95–0.96) | 1.00 (1.00–1.00) | 3.19 (3.17–3.25) | 24 min | $5.00 |
| alternator-housing | three.js | 3/3 | 0.98 (0.97–0.98) | 1.00 (1.00–1.00) | 3.47 (3.33–3.58) | 23 min | $5.55 |
| motorcycle-wheel | Blender | 3/3 | 0.99 (0.98–0.99) | 1.00 (1.00–1.00) | 3.44 (3.21–3.58) | 21 min | $4.04 |
| motorcycle-wheel | moon CLI | 3/3 | 0.98 (0.98–0.99) | 1.00 (1.00–1.00) | 3.29 (3.25–3.33) | 25 min | $5.08 |
| motorcycle-wheel | three.js | 3/3 | 0.99 (0.98–1.00) | 1.00 (1.00–1.00) | 3.56 (3.50–3.62) | 19 min | $4.46 |
| sprocket | Blender | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.06 (2.96–3.12) | 11 min | $1.89 |
| sprocket | moon CLI | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.17 (3.08–3.25) | 11 min | $2.10 |
| sprocket | three.js | 3/3 | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3.08 (2.96–3.25) | 9 min | $1.98 |
| bookcase | Blender | 3/3 | 0.79 (0.75–0.83) | 1.00 (1.00–1.00) | 3.65 (3.50–3.75) | 12 min | $2.31 |
| bookcase | moon CLI | 3/3 | 0.78 (0.75–0.80) | 1.00 (0.99–1.00) | 3.51 (3.46–3.58) | 11 min | $2.86 |
| bookcase | three.js | 3/3 | 0.77 (0.76–0.78) | 1.00 (1.00–1.00) | 3.56 (3.25–3.71) | 9 min | $2.51 |
| office-chair | Blender | 3/3 | 0.17 (0.12–0.20) | 0.61 (0.51–0.70) | 3.35 (3.33–3.38) | 17 min | $3.62 |
| office-chair | moon CLI | 3/3 | 0.20 (0.19–0.22) | 0.67 (0.63–0.75) | 3.43 (3.38–3.50) | 18 min | $4.29 |
| office-chair | three.js | 3/3 | 0.18 (0.17–0.18) | 0.64 (0.57–0.72) | 3.32 (3.25–3.38) | 16 min | $4.25 |
| stool | Blender | 3/3 | 0.52 (0.35–0.63) | 0.91 (0.84–0.95) | 3.46 (3.33–3.54) | 14 min | $2.64 |
| stool | moon CLI | 3/3 | 0.60 (0.58–0.62) | 0.97 (0.96–0.99) | 3.43 (3.29–3.54) | 11 min | $3.10 |
| stool | three.js | 3/3 | 0.64 (0.62–0.65) | 0.95 (0.92–0.98) | 3.47 (3.42–3.54) | 10 min | $2.56 |

## All runs

One row per run in each table. Each table holds what one stage of `bench.py` measured.

### Shape score: `bench.py score`

No AI is involved. Delivered: `result.glb` exists, loads and has at least one triangle. F-score of the visible surface at a tolerance of 0.25, 0.5, 1 and 2 % of the reference's diagonal, after fitting the position. From each run's `score.json`.

| Object | Tool | Run | Delivered | F 0.25 % | F 0.5 % | F 1 % | F 2 % |
|---|---|---|---|---|---|---|---|
| alternator-housing | Blender | 20261223-072450/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| alternator-housing | moon CLI | 20261223-072450/1 | yes | 0.95 | 0.99 | 1.00 | 1.00 |
| alternator-housing | three.js | 20261223-072450/1 | yes | 0.97 | 1.00 | 1.00 | 1.00 |
| bookcase | Blender | 20261223-072450/1 | yes | 0.83 | 0.95 | 1.00 | 1.00 |
| bookcase | moon CLI | 20261223-072450/1 | yes | 0.80 | 0.93 | 0.99 | 1.00 |
| bookcase | three.js | 20261223-072450/1 | yes | 0.76 | 0.90 | 1.00 | 1.00 |
| cabinet | Blender | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | moon CLI | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | three.js | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | Blender | 20261223-072450/1 | yes | 0.99 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | moon CLI | 20261223-072450/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | three.js | 20261223-072450/1 | yes | 0.99 | 1.00 | 1.00 | 1.00 |
| office-chair | Blender | 20261223-072450/1 | yes | 0.20 | 0.41 | 0.70 | 0.92 |
| office-chair | moon CLI | 20261223-072450/1 | yes | 0.22 | 0.45 | 0.75 | 0.92 |
| office-chair | three.js | 20261223-072450/1 | yes | 0.17 | 0.34 | 0.57 | 0.81 |
| peek-connector | Blender | 20261223-072450/1 | yes | 0.88 | 0.91 | 1.00 | 1.00 |
| peek-connector | moon CLI | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| peek-connector | three.js | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | Blender | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | moon CLI | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | three.js | 20261223-072450/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| stool | Blender | 20261223-072450/1 | yes | 0.57 | 0.81 | 0.95 | 1.00 |
| stool | moon CLI | 20261223-072450/1 | yes | 0.62 | 0.80 | 0.99 | 1.00 |
| stool | three.js | 20261223-072450/1 | yes | 0.65 | 0.80 | 0.95 | 1.00 |
| villa | Blender | 20261223-072450/1 | yes | 0.88 | 0.91 | 0.99 | 0.99 |
| villa | moon CLI | 20261223-072450/1 | yes | 0.91 | 0.93 | 0.98 | 0.99 |
| villa | three.js | 20261223-072450/1 | yes | 0.93 | 0.94 | 0.99 | 0.99 |
| alternator-housing | Blender | 20261223-195611/1 | yes | 0.97 | 1.00 | 1.00 | 1.00 |
| alternator-housing | moon CLI | 20261223-195611/1 | yes | 0.96 | 0.99 | 1.00 | 1.00 |
| alternator-housing | three.js | 20261223-195611/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| bookcase | Blender | 20261223-195611/1 | yes | 0.75 | 0.95 | 1.00 | 1.00 |
| bookcase | moon CLI | 20261223-195611/1 | yes | 0.80 | 0.94 | 1.00 | 1.00 |
| bookcase | three.js | 20261223-195611/1 | yes | 0.77 | 0.91 | 1.00 | 1.00 |
| cabinet | Blender | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | moon CLI | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | three.js | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | Blender | 20261223-195611/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | moon CLI | 20261223-195611/1 | yes | 0.98 | 0.99 | 1.00 | 1.00 |
| motorcycle-wheel | three.js | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| office-chair | Blender | 20261223-195611/1 | yes | 0.12 | 0.25 | 0.51 | 0.79 |
| office-chair | moon CLI | 20261223-195611/1 | yes | 0.20 | 0.39 | 0.64 | 0.85 |
| office-chair | three.js | 20261223-195611/1 | yes | 0.18 | 0.37 | 0.72 | 0.89 |
| peek-connector | Blender | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| peek-connector | moon CLI | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| peek-connector | three.js | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | Blender | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | moon CLI | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | three.js | 20261223-195611/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| stool | Blender | 20261223-195611/1 | yes | 0.35 | 0.72 | 0.84 | 1.00 |
| stool | moon CLI | 20261223-195611/1 | yes | 0.62 | 0.82 | 0.97 | 1.00 |
| stool | three.js | 20261223-195611/1 | yes | 0.63 | 0.80 | 0.98 | 1.00 |
| villa | Blender | 20261223-195611/1 | yes | 0.93 | 0.94 | 0.99 | 0.99 |
| villa | moon CLI | 20261223-195611/1 | yes | 0.84 | 0.86 | 0.99 | 0.99 |
| villa | three.js | 20261223-195611/1 | yes | 0.93 | 0.94 | 0.99 | 0.99 |
| alternator-housing | Blender | 20261224-075423/1 | yes | 0.97 | 1.00 | 1.00 | 1.00 |
| alternator-housing | moon CLI | 20261224-075423/1 | yes | 0.95 | 1.00 | 1.00 | 1.00 |
| alternator-housing | three.js | 20261224-075423/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| bookcase | Blender | 20261224-075423/1 | yes | 0.79 | 0.93 | 1.00 | 1.00 |
| bookcase | moon CLI | 20261224-075423/1 | yes | 0.75 | 0.94 | 1.00 | 1.00 |
| bookcase | three.js | 20261224-075423/1 | yes | 0.78 | 0.93 | 1.00 | 1.00 |
| cabinet | Blender | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | moon CLI | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| cabinet | three.js | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | Blender | 20261224-075423/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | moon CLI | 20261224-075423/1 | yes | 0.99 | 1.00 | 1.00 | 1.00 |
| motorcycle-wheel | three.js | 20261224-075423/1 | yes | 0.98 | 1.00 | 1.00 | 1.00 |
| office-chair | Blender | 20261224-075423/1 | yes | 0.17 | 0.33 | 0.63 | 0.90 |
| office-chair | moon CLI | 20261224-075423/1 | yes | 0.19 | 0.36 | 0.63 | 0.86 |
| office-chair | three.js | 20261224-075423/1 | yes | 0.18 | 0.36 | 0.63 | 0.87 |
| peek-connector | Blender | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| peek-connector | moon CLI | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| peek-connector | three.js | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | Blender | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | moon CLI | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| sprocket | three.js | 20261224-075423/1 | yes | 1.00 | 1.00 | 1.00 | 1.00 |
| stool | Blender | 20261224-075423/1 | yes | 0.63 | 0.80 | 0.95 | 1.00 |
| stool | moon CLI | 20261224-075423/1 | yes | 0.58 | 0.79 | 0.96 | 1.00 |
| stool | three.js | 20261224-075423/1 | yes | 0.62 | 0.79 | 0.92 | 1.00 |
| villa | Blender | 20261224-075423/1 | yes | 0.95 | 0.96 | 0.99 | 0.99 |
| villa | moon CLI | 20261224-075423/1 | yes | 0.93 | 0.94 | 0.99 | 0.99 |
| villa | three.js | 20261224-075423/1 | yes | 0.84 | 0.85 | 0.99 | 0.99 |

### Visual score: `bench.py judge`

Each judge gives every result a score from 0 to 4 on each of the four criteria, three times, once with each label. The criteria columns are the means of both judges. The GPT-6 Astra and Claude Fable 5.2 columns are each judge's score, the mean of its four criteria, and the visual score is the mean of both. From each run's `visual.json`, with every answer and its reason in `judge/<task>/<n>/` of the runs folder.

| Object | Tool | Run | Completeness | Shape and layout | Materials and finish | Clean geometry | Score: GPT-6 Astra | Score: Claude Fable 5.2 | Visual score |
|---|---|---|---|---|---|---|---|---|---|
| alternator-housing | Blender | 20261223-072450/1 | 4.00 | 3.50 | 2.83 | 3.00 | 3.17 | 3.50 | 3.33 |
| alternator-housing | moon CLI | 20261223-072450/1 | 3.67 | 3.17 | 3.00 | 3.17 | 3.25 | 3.25 | 3.25 |
| alternator-housing | three.js | 20261223-072450/1 | 4.00 | 3.50 | 3.00 | 3.50 | 3.25 | 3.75 | 3.50 |
| bookcase | Blender | 20261223-072450/1 | 4.00 | 4.00 | 3.00 | 4.00 | 3.75 | 3.75 | 3.75 |
| bookcase | moon CLI | 20261223-072450/1 | 4.00 | 4.00 | 2.00 | 3.83 | 3.42 | 3.50 | 3.46 |
| bookcase | three.js | 20261223-072450/1 | 4.00 | 3.83 | 2.17 | 3.00 | 3.25 | 3.25 | 3.25 |
| cabinet | Blender | 20261223-072450/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| cabinet | moon CLI | 20261223-072450/1 | 4.00 | 4.00 | 2.33 | 4.00 | 3.50 | 3.67 | 3.58 |
| cabinet | three.js | 20261223-072450/1 | 4.00 | 3.50 | 1.00 | 4.00 | 3.25 | 3.00 | 3.12 |
| motorcycle-wheel | Blender | 20261223-072450/1 | 3.83 | 3.50 | 3.00 | 3.83 | 3.33 | 3.75 | 3.54 |
| motorcycle-wheel | moon CLI | 20261223-072450/1 | 3.67 | 3.33 | 2.17 | 3.83 | 3.17 | 3.33 | 3.25 |
| motorcycle-wheel | three.js | 20261223-072450/1 | 3.83 | 3.50 | 3.00 | 3.67 | 3.25 | 3.75 | 3.50 |
| office-chair | Blender | 20261223-072450/1 | 4.00 | 3.00 | 3.00 | 3.33 | 3.33 | 3.33 | 3.33 |
| office-chair | moon CLI | 20261223-072450/1 | 4.00 | 3.00 | 3.17 | 3.83 | 3.50 | 3.50 | 3.50 |
| office-chair | three.js | 20261223-072450/1 | 4.00 | 2.83 | 3.00 | 3.50 | 3.33 | 3.33 | 3.33 |
| peek-connector | Blender | 20261223-072450/1 | 4.00 | 3.50 | 2.00 | 4.00 | 3.33 | 3.42 | 3.38 |
| peek-connector | moon CLI | 20261223-072450/1 | 4.00 | 3.00 | 3.00 | 3.33 | 3.25 | 3.42 | 3.33 |
| peek-connector | three.js | 20261223-072450/1 | 4.00 | 4.00 | 2.00 | 3.83 | 3.50 | 3.42 | 3.46 |
| sprocket | Blender | 20261223-072450/1 | 4.00 | 3.00 | 1.17 | 3.67 | 3.00 | 2.92 | 2.96 |
| sprocket | moon CLI | 20261223-072450/1 | 4.00 | 3.00 | 1.67 | 4.00 | 3.00 | 3.33 | 3.17 |
| sprocket | three.js | 20261223-072450/1 | 4.00 | 3.00 | 1.33 | 3.83 | 3.00 | 3.08 | 3.04 |
| stool | Blender | 20261223-072450/1 | 4.00 | 3.00 | 2.67 | 3.67 | 3.33 | 3.33 | 3.33 |
| stool | moon CLI | 20261223-072450/1 | 4.00 | 3.17 | 3.00 | 4.00 | 3.50 | 3.58 | 3.54 |
| stool | three.js | 20261223-072450/1 | 4.00 | 3.33 | 2.50 | 4.00 | 3.50 | 3.42 | 3.46 |
| villa | Blender | 20261223-072450/1 | 3.00 | 3.00 | 2.00 | 3.17 | 2.75 | 2.83 | 2.79 |
| villa | moon CLI | 20261223-072450/1 | 3.00 | 3.00 | 2.33 | 3.00 | 2.75 | 2.92 | 2.83 |
| villa | three.js | 20261223-072450/1 | 3.00 | 3.00 | 2.33 | 3.17 | 2.75 | 3.00 | 2.88 |
| alternator-housing | Blender | 20261223-195611/1 | 4.00 | 3.00 | 3.00 | 3.50 | 3.25 | 3.50 | 3.38 |
| alternator-housing | moon CLI | 20261223-195611/1 | 3.67 | 3.00 | 3.00 | 3.00 | 3.25 | 3.08 | 3.17 |
| alternator-housing | three.js | 20261223-195611/1 | 4.00 | 3.50 | 2.33 | 3.50 | 3.17 | 3.50 | 3.33 |
| bookcase | Blender | 20261223-195611/1 | 4.00 | 3.83 | 3.00 | 4.00 | 3.67 | 3.75 | 3.71 |
| bookcase | moon CLI | 20261223-195611/1 | 4.00 | 3.83 | 2.50 | 4.00 | 3.67 | 3.50 | 3.58 |
| bookcase | three.js | 20261223-195611/1 | 4.00 | 3.83 | 3.00 | 4.00 | 3.67 | 3.75 | 3.71 |
| cabinet | Blender | 20261223-195611/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| cabinet | moon CLI | 20261223-195611/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| cabinet | three.js | 20261223-195611/1 | 4.00 | 4.00 | 1.33 | 4.00 | 3.42 | 3.25 | 3.33 |
| motorcycle-wheel | Blender | 20261223-195611/1 | 4.00 | 3.33 | 3.00 | 4.00 | 3.67 | 3.50 | 3.58 |
| motorcycle-wheel | moon CLI | 20261223-195611/1 | 4.00 | 3.00 | 2.83 | 3.33 | 3.33 | 3.25 | 3.29 |
| motorcycle-wheel | three.js | 20261223-195611/1 | 4.00 | 3.67 | 3.00 | 3.83 | 3.50 | 3.75 | 3.62 |
| office-chair | Blender | 20261223-195611/1 | 4.00 | 3.17 | 3.00 | 3.17 | 3.25 | 3.42 | 3.33 |
| office-chair | moon CLI | 20261223-195611/1 | 4.00 | 3.00 | 3.17 | 3.50 | 3.42 | 3.42 | 3.42 |
| office-chair | three.js | 20261223-195611/1 | 4.00 | 3.00 | 3.50 | 3.00 | 3.25 | 3.50 | 3.38 |
| peek-connector | Blender | 20261223-195611/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| peek-connector | moon CLI | 20261223-195611/1 | 4.00 | 4.00 | 3.00 | 4.00 | 3.75 | 3.75 | 3.75 |
| peek-connector | three.js | 20261223-195611/1 | 4.00 | 4.00 | 1.67 | 4.00 | 3.50 | 3.33 | 3.42 |
| sprocket | Blender | 20261223-195611/1 | 4.00 | 3.00 | 1.50 | 4.00 | 3.00 | 3.25 | 3.12 |
| sprocket | moon CLI | 20261223-195611/1 | 4.00 | 3.00 | 1.33 | 4.00 | 3.00 | 3.17 | 3.08 |
| sprocket | three.js | 20261223-195611/1 | 4.00 | 3.00 | 1.00 | 3.83 | 3.00 | 2.92 | 2.96 |
| stool | Blender | 20261223-195611/1 | 4.00 | 3.00 | 3.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| stool | moon CLI | 20261223-195611/1 | 4.00 | 3.00 | 3.00 | 3.83 | 3.50 | 3.42 | 3.46 |
| stool | three.js | 20261223-195611/1 | 4.00 | 3.00 | 2.67 | 4.00 | 3.50 | 3.33 | 3.42 |
| villa | Blender | 20261223-195611/1 | 3.17 | 3.00 | 2.33 | 2.83 | 2.67 | 3.00 | 2.83 |
| villa | moon CLI | 20261223-195611/1 | 3.00 | 3.00 | 2.00 | 3.00 | 2.75 | 2.75 | 2.75 |
| villa | three.js | 20261223-195611/1 | 3.17 | 3.00 | 2.17 | 2.83 | 2.67 | 2.92 | 2.79 |
| alternator-housing | Blender | 20261224-075423/1 | 4.00 | 3.17 | 2.83 | 3.17 | 3.25 | 3.33 | 3.29 |
| alternator-housing | moon CLI | 20261224-075423/1 | 3.67 | 3.00 | 2.83 | 3.17 | 3.25 | 3.08 | 3.17 |
| alternator-housing | three.js | 20261224-075423/1 | 4.00 | 3.83 | 3.00 | 3.50 | 3.42 | 3.75 | 3.58 |
| bookcase | Blender | 20261224-075423/1 | 4.00 | 3.67 | 2.33 | 4.00 | 3.50 | 3.50 | 3.50 |
| bookcase | moon CLI | 20261224-075423/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| bookcase | three.js | 20261224-075423/1 | 4.00 | 3.83 | 3.00 | 4.00 | 3.67 | 3.75 | 3.71 |
| cabinet | Blender | 20261224-075423/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| cabinet | moon CLI | 20261224-075423/1 | 4.00 | 4.00 | 2.33 | 4.00 | 3.50 | 3.67 | 3.58 |
| cabinet | three.js | 20261224-075423/1 | 4.00 | 3.33 | 1.50 | 4.00 | 3.33 | 3.08 | 3.21 |
| motorcycle-wheel | Blender | 20261224-075423/1 | 3.50 | 3.00 | 2.33 | 4.00 | 3.17 | 3.25 | 3.21 |
| motorcycle-wheel | moon CLI | 20261224-075423/1 | 3.67 | 3.00 | 3.00 | 3.67 | 3.17 | 3.50 | 3.33 |
| motorcycle-wheel | three.js | 20261224-075423/1 | 3.67 | 3.50 | 3.00 | 4.00 | 3.33 | 3.75 | 3.54 |
| office-chair | Blender | 20261224-075423/1 | 4.00 | 3.17 | 3.33 | 3.00 | 3.25 | 3.50 | 3.38 |
| office-chair | moon CLI | 20261224-075423/1 | 4.00 | 3.17 | 3.33 | 3.00 | 3.17 | 3.58 | 3.38 |
| office-chair | three.js | 20261224-075423/1 | 4.00 | 3.00 | 3.00 | 3.00 | 3.25 | 3.25 | 3.25 |
| peek-connector | Blender | 20261224-075423/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| peek-connector | moon CLI | 20261224-075423/1 | 4.00 | 4.00 | 3.00 | 4.00 | 3.75 | 3.75 | 3.75 |
| peek-connector | three.js | 20261224-075423/1 | 4.00 | 4.00 | 2.00 | 4.00 | 3.50 | 3.50 | 3.50 |
| sprocket | Blender | 20261224-075423/1 | 4.00 | 3.33 | 1.00 | 4.00 | 3.00 | 3.17 | 3.08 |
| sprocket | moon CLI | 20261224-075423/1 | 4.00 | 3.33 | 2.00 | 3.67 | 3.08 | 3.42 | 3.25 |
| sprocket | three.js | 20261224-075423/1 | 4.00 | 3.33 | 1.67 | 4.00 | 3.08 | 3.42 | 3.25 |
| stool | Blender | 20261224-075423/1 | 4.00 | 3.17 | 3.00 | 4.00 | 3.50 | 3.58 | 3.54 |
| stool | moon CLI | 20261224-075423/1 | 4.00 | 3.17 | 2.00 | 4.00 | 3.25 | 3.33 | 3.29 |
| stool | three.js | 20261224-075423/1 | 4.00 | 3.17 | 3.00 | 4.00 | 3.50 | 3.58 | 3.54 |
| villa | Blender | 20261224-075423/1 | 3.00 | 3.00 | 2.50 | 2.83 | 2.58 | 3.08 | 2.83 |
| villa | moon CLI | 20261224-075423/1 | 3.00 | 3.00 | 2.00 | 2.67 | 2.58 | 2.75 | 2.67 |
| villa | three.js | 20261224-075423/1 | 3.00 | 3.00 | 2.17 | 2.67 | 2.58 | 2.83 | 2.71 |

How well the judges agree, over 81 judged results: mean absolute difference of their scores 0.15, Spearman rank correlation 0.71. Undelivered runs are not judged and score 0.

### Run: `bench.py run`

Time in minutes, cost in US dollars at API prices, from each run's `run.json`. Lines of code written by the agent, counted in its files.

| Object | Tool | Run | Time | Cost | Lines of code |
|---|---|---|---|---|---|
| alternator-housing | Blender | 20261223-072450/1 | 24 | 3.64 | 334 |
| alternator-housing | moon CLI | 20261223-072450/1 | 27 | 5.76 | 942 |
| alternator-housing | three.js | 20261223-072450/1 | 21 | 5.84 | 530 |
| bookcase | Blender | 20261223-072450/1 | 14 | 2.42 | 557 |
| bookcase | moon CLI | 20261223-072450/1 | 11 | 3.17 | 1064 |
| bookcase | three.js | 20261223-072450/1 | 11 | 3.03 | 476 |
| cabinet | Blender | 20261223-072450/1 | 1 | 0.56 | 129 |
| cabinet | moon CLI | 20261223-072450/1 | 2 | 0.82 | 386 |
| cabinet | three.js | 20261223-072450/1 | 1 | 0.59 | 128 |
| motorcycle-wheel | Blender | 20261223-072450/1 | 26 | 4.81 | 545 |
| motorcycle-wheel | moon CLI | 20261223-072450/1 | 25 | 5.18 | 1005 |
| motorcycle-wheel | three.js | 20261223-072450/1 | 17 | 4.01 | 482 |
| office-chair | Blender | 20261223-072450/1 | 20 | 3.96 | 584 |
| office-chair | moon CLI | 20261223-072450/1 | 17 | 3.86 | 1208 |
| office-chair | three.js | 20261223-072450/1 | 14 | 3.50 | 580 |
| peek-connector | Blender | 20261223-072450/1 | 3 | 0.88 | 134 |
| peek-connector | moon CLI | 20261223-072450/1 | 6 | 1.45 | 425 |
| peek-connector | three.js | 20261223-072450/1 | 3 | 1.01 | 139 |
| sprocket | Blender | 20261223-072450/1 | 10 | 1.95 | 246 |
| sprocket | moon CLI | 20261223-072450/1 | 12 | 2.21 | 883 |
| sprocket | three.js | 20261223-072450/1 | 9 | 2.04 | 407 |
| stool | Blender | 20261223-072450/1 | 14 | 2.64 | 423 |
| stool | moon CLI | 20261223-072450/1 | 13 | 3.33 | 1348 |
| stool | three.js | 20261223-072450/1 | 10 | 2.79 | 420 |
| villa | Blender | 20261223-072450/1 | 8 | 2.43 | 296 |
| villa | moon CLI | 20261223-072450/1 | 11 | 3.72 | 950 |
| villa | three.js | 20261223-072450/1 | 8 | 2.80 | 404 |
| alternator-housing | Blender | 20261223-195611/1 | 15 | 4.25 | 302 |
| alternator-housing | moon CLI | 20261223-195611/1 | 23 | 5.27 | 786 |
| alternator-housing | three.js | 20261223-195611/1 | 21 | 5.43 | 481 |
| bookcase | Blender | 20261223-195611/1 | 12 | 2.47 | 357 |
| bookcase | moon CLI | 20261223-195611/1 | 10 | 2.62 | 693 |
| bookcase | three.js | 20261223-195611/1 | 8 | 2.27 | 564 |
| cabinet | Blender | 20261223-195611/1 | 1 | 0.56 | 95 |
| cabinet | moon CLI | 20261223-195611/1 | 2 | 0.87 | 359 |
| cabinet | three.js | 20261223-195611/1 | 1 | 0.59 | 132 |
| motorcycle-wheel | Blender | 20261223-195611/1 | 18 | 4.01 | 444 |
| motorcycle-wheel | moon CLI | 20261223-195611/1 | 25 | 4.53 | 956 |
| motorcycle-wheel | three.js | 20261223-195611/1 | 19 | 4.37 | 373 |
| office-chair | Blender | 20261223-195611/1 | 14 | 3.04 | 511 |
| office-chair | moon CLI | 20261223-195611/1 | 16 | 4.10 | 1506 |
| office-chair | three.js | 20261223-195611/1 | 19 | 5.10 | 658 |
| peek-connector | Blender | 20261223-195611/1 | 4 | 1.34 | 199 |
| peek-connector | moon CLI | 20261223-195611/1 | 4 | 1.22 | 501 |
| peek-connector | three.js | 20261223-195611/1 | 3 | 1.02 | 148 |
| sprocket | Blender | 20261223-195611/1 | 11 | 1.81 | 625 |
| sprocket | moon CLI | 20261223-195611/1 | 13 | 2.38 | 536 |
| sprocket | three.js | 20261223-195611/1 | 8 | 1.90 | 390 |
| stool | Blender | 20261223-195611/1 | 14 | 2.76 | 378 |
| stool | moon CLI | 20261223-195611/1 | 9 | 2.97 | 730 |
| stool | three.js | 20261223-195611/1 | 9 | 2.54 | 376 |
| villa | Blender | 20261223-195611/1 | 11 | 2.83 | 351 |
| villa | moon CLI | 20261223-195611/1 | 10 | 3.05 | 896 |
| villa | three.js | 20261223-195611/1 | 9 | 3.21 | 386 |
| alternator-housing | Blender | 20261224-075423/1 | 24 | 5.79 | 523 |
| alternator-housing | moon CLI | 20261224-075423/1 | 20 | 3.95 | 2815 |
| alternator-housing | three.js | 20261224-075423/1 | 26 | 5.37 | 476 |
| bookcase | Blender | 20261224-075423/1 | 12 | 2.05 | 384 |
| bookcase | moon CLI | 20261224-075423/1 | 11 | 2.80 | 866 |
| bookcase | three.js | 20261224-075423/1 | 8 | 2.24 | 589 |
| cabinet | Blender | 20261224-075423/1 | 1 | 0.60 | 119 |
| cabinet | moon CLI | 20261224-075423/1 | 2 | 0.81 | 341 |
| cabinet | three.js | 20261224-075423/1 | 1 | 0.72 | 130 |
| motorcycle-wheel | Blender | 20261224-075423/1 | 18 | 3.29 | 535 |
| motorcycle-wheel | moon CLI | 20261224-075423/1 | 26 | 5.52 | 1314 |
| motorcycle-wheel | three.js | 20261224-075423/1 | 20 | 4.99 | 422 |
| office-chair | Blender | 20261224-075423/1 | 17 | 3.87 | 441 |
| office-chair | moon CLI | 20261224-075423/1 | 19 | 4.91 | 1623 |
| office-chair | three.js | 20261224-075423/1 | 15 | 4.16 | 640 |
| peek-connector | Blender | 20261224-075423/1 | 4 | 1.30 | 174 |
| peek-connector | moon CLI | 20261224-075423/1 | 4 | 1.49 | 488 |
| peek-connector | three.js | 20261224-075423/1 | 4 | 1.25 | 153 |
| sprocket | Blender | 20261224-075423/1 | 12 | 1.91 | 285 |
| sprocket | moon CLI | 20261224-075423/1 | 10 | 1.72 | 588 |
| sprocket | three.js | 20261224-075423/1 | 10 | 1.99 | 743 |
| stool | Blender | 20261224-075423/1 | 14 | 2.51 | 380 |
| stool | moon CLI | 20261224-075423/1 | 10 | 3.01 | 784 |
| stool | three.js | 20261224-075423/1 | 10 | 2.36 | 350 |
| villa | Blender | 20261224-075423/1 | 15 | 2.95 | 314 |
| villa | moon CLI | 20261224-075423/1 | 12 | 3.79 | 997 |
| villa | three.js | 20261224-075423/1 | 10 | 3.37 | 379 |
