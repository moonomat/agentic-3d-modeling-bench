# Agentic 3D Modeling Bench

**Does it matter what an AI agent writes 3D models in?**

An AI coding agent builds a 3D model of a real object from technical drawings, a 3D scan or product photos. It builds each object with three tools in turn:

- [Blender](https://www.blender.org), scripted in Python
- the [moon CLI](https://github.com/moonomat/moon-cli), which runs design files in the [Moon language](https://moonomat.com/docs/moon-spec)
- [three.js](https://threejs.org), a JavaScript library, run in Node.js

Agent, prompt, input and time limit stay the same. We compare each result with an existing 3D model of the object, which the agent never sees, for shape and for looks.

> Made by Moonomat, the makers of Moon. The prompts, the agents' code and all scores are in this repository. Agent runs vary, so every object runs three times with each tool.

## Results

<!-- results:start -->

![Summary card](results/card.png)

| Tool | Delivered | Shape: F-score at 0.25 % | Visual: judge score 0–4 | Time | Cost |
|---|---|---|---|---|---|
| Blender | 27/27 | **0.81** (0.79–0.83) | 3.34 (3.31–3.37) | 112 min | $23.54 |
| moon CLI | 27/27 | **0.82** (0.82–0.83) | 3.33 (3.29–3.36) | 116 min | $28.18 |
| three.js | 27/27 | **0.83** (0.82–0.83) | 3.33 (3.29–3.36) | 99 min | $26.17 |

Mean over the 9 objects, each the mean of its runs. In brackets: a 95 % interval from the variation between runs (bootstrap), a rough guide with few runs. Bold: within 0.05 F-score of the best tool. Time and cost: one run of each of the 9 objects, cost at API prices.

Agent: Claude Code with Claude Opus 5.6 at high effort. 9 objects, 3 runs per tool and object, at most 30 minutes per run.

Versions: Claude Code 2.1.354, Blender 4.5.18, moon CLI build 6ce32dff2b49dd9a, moon launcher 0.1.0, three.js 0.187.0, Node.js v22.24.0, Python 3.13.5, NumPy 2.5.5, Pillow 13.0.0, Chrome 159.0.8154.112.

<!-- results:end -->

### Per object

Each object's input, then the median run of each tool by shape score.

#### From drawings

**Cabinet**

![Cabinet: input](results/inputs/cabinet.jpg)

![Cabinet: Blender, moon CLI and three.js](results/turntables/cabinet.gif)

**PEEK connector**

![PEEK connector: input](results/inputs/peek-connector.jpg)

![PEEK connector: Blender, moon CLI and three.js](results/turntables/peek-connector.gif)

**Villa**

![Villa: input](results/inputs/villa.jpg)

![Villa: Blender, moon CLI and three.js](results/turntables/villa.gif)

#### From 3D scans

A scan has millions of small triangles, and the agent's job is a clean model of the same shape. Below each turntable, the results close up with their triangle edges, at the spot of the input's middle picture.

**Alternator housing**

![Alternator housing: input](results/inputs/alternator-housing.jpg)

![Alternator housing: Blender, moon CLI and three.js](results/turntables/alternator-housing.gif)

![Alternator housing: close-ups of the results at the spot of the scan's close-up](results/closeups/alternator-housing.jpg)

**Motorcycle wheel**

![Motorcycle wheel: input](results/inputs/motorcycle-wheel.jpg)

![Motorcycle wheel: Blender, moon CLI and three.js](results/turntables/motorcycle-wheel.gif)

![Motorcycle wheel: close-ups of the results at the spot of the scan's close-up](results/closeups/motorcycle-wheel.jpg)

**Sprocket**

![Sprocket: input](results/inputs/sprocket.jpg)

![Sprocket: Blender, moon CLI and three.js](results/turntables/sprocket.gif)

![Sprocket: close-ups of the results at the spot of the scan's close-up](results/closeups/sprocket.jpg)

#### From photos

**Bookcase**

![Bookcase: input](results/inputs/bookcase.jpg)

![Bookcase: Blender, moon CLI and three.js](results/turntables/bookcase.gif)

**Office chair**

![Office chair: input](results/inputs/office-chair.jpg)

![Office chair: Blender, moon CLI and three.js](results/turntables/office-chair.gif)

**Stool**

![Stool: input](results/inputs/stool.jpg)

![Stool: Blender, moon CLI and three.js](results/turntables/stool.gif)

Per object and per run, with the F-score at 0.25, 0.5, 1 and 2 %, the judge scores per criterion and the lines of code: [results/results.md](results/results.md). Every run's prompt, code, scores and judge answers: [runs/](runs/). The result models, the agents' logs and the renders are left out for their size, 1–2 GB per round.

## Method

### Tasks

Nine objects, three per kind of input. Each comes with an existing 3D model under an open licence, which serves as ground truth. We made no reference models ourselves.

| Object | Input | Ground truth | Licence |
|---|---|---|---|
| Cabinet | 7 drawing sheets of a chest of drawers, with notes | the CAD model published with the drawings | CC BY-SA 4.0 |
| PEEK connector | 1 manufacturing drawing of a machined part | the STEP model published with the drawing | CC BY 4.0 |
| Villa | 4 sheets of a house: floor plans and elevations, with notes | the building model published with the drawings | CC BY-SA 4.0 |
| Sprocket | 3D scan of a motorcycle sprocket | the scan | CC BY 4.0 |
| Motorcycle wheel | 3D scan of a spoked wheel with tyre | the scan | CC BY 4.0 |
| Alternator housing | 3D scan of a cast housing | the scan | CC BY 4.0 |
| Bookcase | catalogue photos and the overall size | the 3D model of the same product | CC BY 4.0 |
| Stool | catalogue photos and the overall size | the 3D model of the same product | CC BY 4.0 |
| Office chair | catalogue photos and the overall size | the 3D model of the same product | CC BY 4.0 |

The drawings come from open hardware and open architecture projects, the scans from Sketchfab through Objaverse, the photos and models from [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html). Each task's `CREDITS` file in `tasks/` names the author, the source and our changes, such as a removed title block or a scan converted from millimetres to metres.

### How a task works

1. The agent gets the prompt and the input in `input/`. It never sees the ground truth.
2. It saves its model as `result.glb`.
3. We compare the result with the ground truth: surface against surface for the shape, renders from the same cameras for the looks.

For a scan the ground truth is the scan itself, so the agent sees it. The prompt asks for a clean model built from dimensions, not from the scan's triangles. Every result has at most a quarter of the scan's triangles, and its code is in the run folder.

### Prompt

One prompt for every task and tool, [prompts/build.md](prompts/build.md). `{tool}` is the tool's name. `{input}`, `{look}` and `{pose}` come from the kind of input ([prompts/inputs.json](prompts/inputs.json)) and from the object's `task.json`, which gives its size or its front. Drawings have no `{look}`.

```text
Using {tool}, build a parametric 3D model of the object described in input/.

{input}

Model all visible parts with their shapes, dimensions, positions and openings. Build the model from dimensions and operations that can be changed later. Only surfaces that can be seen from outside count. Leave out logos and lettering.

{look}

Save the final model as result.glb in the working folder, written by {tool}: in metres at real size, with Y up. {pose}
```

### Runs

- **Agent:** Claude Code with Claude Opus 5.6, effort set to high, as installed: no `CLAUDE.md`, skills or MCP servers.
- **Workspace:** a fresh container per run, one image per tool (see [Tool setup](#tool-setup)).
- **Network:** only the Anthropic API and the npm and Python package registries, through a proxy ([docker/proxy/allowlist.txt](docker/proxy/allowlist.txt)). Web search and web fetch are off, so the agent cannot download the ground truth.
- **Time:** at most 30 minutes. Three minutes before the end, the agent is told the time left and asked to finish. The last saved `result.glb` counts.
- **Delivered:** `result.glb` exists, loads and has at least one triangle. Otherwise the run scores 0.
- **Repeats:** 3 runs per tool and object, 81 in total, in three rounds. The runs go one at a time, the three tools in turn for each object, so machine load affects all tools alike.
- **Checks:** each run records which code files changed after the last `result.glb`. For the moon CLI, the final design file runs again in a fresh container, which must give the same `result.glb`.

### Tool setup

Each tool is installed the way its documentation tells a new user, with nothing added. Versions are pinned in `docker/` and recorded with each run, with one exception: moonomat.com serves only the latest moon runtime, so an image gets the one current when it is built. Our three rounds used moon 863, build 6ce32dff2b49dd9a. If the pinned Chrome is no longer available, the image takes the current one.

| Tool | Setup |
|---|---|
| Blender | Download Blender 4.5 LTS, unpack it and add it to the PATH. Its Python comes with it. |
| moon CLI | `npm install -g @moonomat/moon`, with Node.js 22.12 or newer |
| three.js | `npm install three` in the workspace, with Node.js |

Moon is new, so the moon CLI explains it to the agent with `moon get-started`. For Blender and three.js the agent relies on what the model already knows. Every workspace also has Google Chrome (`moon render` needs it), Python 3, NumPy and Pillow.

### Scoring

**Shape: F-score.** How much of the surface lies where it should.

1. Sample the surfaces of the result and of the ground truth evenly, at least 1.5 million points each.
2. Keep only points visible from outside, from any of 60 directions around the object.
3. Move the result to fit the ground truth best. The fit ignores the worst 15 % of point pairs, so a stray or missing part cannot pull the rest. Scale and rotation are not fitted: the input gives the size and the prompt the axes.
4. Precision P is the share of result points within τ of the ground truth, recall R the share of ground-truth points within τ of the result. F = 2PR / (P + R).
5. τ is 0.25, 0.5, 1 and 2 % of the ground truth's bounding-box diagonal. The summary uses 0.25 % (2.5 mm for a 1 m diagonal), because at 1 % seven of the nine objects score 0.99 or more with every tool.

**Visual: judge score.** How close the result looks to the original.

1. Render each result and the ground truth with the [Khronos glTF Sample Viewer](https://github.com/KhronosGroup/glTF-Sample-Renderer) in neutral light, seven views at 1024 × 1024 pixels: front-right in perspective, front, side and top, from behind, from below, and low from the side.
2. A set is one run of each tool for the same object. The first runs form set 1, and so on.
3. An AI judge gets four images in an empty folder: the ground truth, and the set's results labelled A, B and C, each with its seven views. It sees nothing else, no file names, logs or code. It scores each result from 0 to 4 on completeness, shape and layout, materials and finish, and clean geometry, each with a one-line reason ([scoring/judge-prompt.md](scoring/judge-prompt.md)).
4. Two judges, GPT-6 Astra (through Codex) and Claude Fable 5.2 (through Claude Code), judge every set three times. A, B and C rotate, so each result appears once in each position. A run's visual score is the mean of the four criteria over both judges. [results/results.md](results/results.md) shows each judge and how well they agree.

**Summary per tool.** Delivered runs out of 27. For shape and for looks, the mean over the nine objects, each object counted once with the mean of its three runs. With it, a 95 % interval from resampling each object's runs 10,000 times (bootstrap), a rough guide with three runs. Time and cost are for one run of every object, at API prices. The pictures show the median run of each tool and object by F-score at 0.25 %.

**On par:** a tool is on par on shape when its mean is within 0.05 F-score of the best tool. The judge score has no such margin. We chose the summary measure, F at 0.25 % and the mean with an interval, after the three rounds, when the median F at 1 % came out as 1.00 for every tool. [results/results.md](results/results.md) has all four tolerances.

### Key decisions

| Decision | Reason |
|---|---|
| Only the tool differs | Differences then come from the tool, from what the model knows about it, and from run-to-run variation, which we report. |
| Inputs a designer would get | Drawings, scans and photos, not renders of the ground truth. Whoever has the 3D model could hand over the model itself. |
| Existing ground truth only | Reference models we made ourselves could favour a tool. |
| One prompt for all objects | Only the kind of input, the size and the front differ, so nothing steers the agent and anyone can add a task. |
| Real size, only position fitted | The input gives the size, so a wrong size counts against the result. |
| Only the outside is scored | Parts inside the object cannot be inferred from the input. |
| Judge scores, not ranks | A score shows how large a difference is. Rotating the order evens out any preference for a position. |
| A neutral renderer | No result is judged in its own tool's renderer. |
| Procedural textures only | Looks have to be built, not copied from the photos or the scan. |
| 30 minutes, high effort | Models reach their final shape well within that. A round of 27 runs takes about 5.5 hours. |
| No combined score | Any weighting would be arbitrary, so shape and looks stay separate. |

### Limitations

- One agent and model, Claude Code with Claude Opus 5.6. Others may use the tools differently.
- One judge comes from the same company as the agent.
- The tools bring different help. The moon CLI explains Moon, renders the model and compares it with a mesh. Blender has its own renderers. three.js in Node has neither a renderer nor a canvas, which also makes textures harder.
- Nine objects. Five of them score 0.95 or more with every tool even at 0.25 %, so they barely tell the tools apart. The largest difference between the tools is on the stool.
- The judge score barely tells the tools apart: all three are about 3.3 of 4. For the drawings and the uncoloured scans, the materials criterion has little colour to compare.
- Three runs per object. The spread between the runs of one tool is often as large as the difference between tools.
- How easy a model is to change later is not measured.

## Reproduce

You need a Linux machine with Docker (usable without sudo), Python 3.11 or newer with venv (on Ubuntu the `python3-venv` package), Node.js 22 and Google Chrome. The runs and the first judge need [Claude Code](https://claude.com/claude-code) with a Claude subscription, the second judge [Codex](https://github.com/openai/codex) with a ChatGPT subscription.

```text
git clone https://github.com/moonomat/agentic-3d-modeling-bench
cd agentic-3d-modeling-bench
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python bench.py setup
```

`setup` builds the container images, unpacks the scans (stored as `scan.glb.xz`) and checks the tasks.

The run containers log in with a long-lived token of your Claude subscription, not an API key. Create it once:

```text
claude setup-token
mkdir -p ~/.agentic-3d-modeling-bench
cat > ~/.agentic-3d-modeling-bench/token    # paste the token, Enter, Ctrl+D
chmod 600 ~/.agentic-3d-modeling-bench/token
```

The environment variable `CLAUDE_CODE_OAUTH_TOKEN` works too. Each container gets the token when its run starts, and it is never stored in an image or in this repository. The judges use the normal logins of `claude` and `codex` on the host, so start each once and log in.

Run every task with every tool once, 27 runs into a new folder `runs/<stamp>`:

```text
python bench.py run
```

A round took us about 5.5 hours and 78 US dollars at API prices. Options:

| Option | Effect |
|---|---|
| `--task sprocket stool`, `--tool moon` | only these tasks or tools |
| `--repeat 3` | three runs of every task and tool |
| `--parallel 3` | the three tools' runs of an object at once |
| `--model`, `--effort`, `--minutes` | the defaults are `claude-opus-5-6`, `high` and 30 |

When the subscription's usage limit stops a run, the run is discarded (its folder becomes `<n>.discarded`) and no further runs start. Once the limit has reset, run the discarded and missing runs of that folder again, fresh and with its settings. This also covers a run cut off by a reboot.

```text
python bench.py run --redo runs/<stamp>
```

Then score, judge and report:

```text
python bench.py score
python bench.py judge
python bench.py report
```

| Stage | What it does | What it writes |
|---|---|---|
| `run` | The agent builds the model. | In each run folder `runs/<stamp>/<task>/<tool>/<n>/`: `prompt.md`, the agent's log `log.jsonl`, its workspace `files/`, `result.glb`, and `run.json` with the outcome, time, cost, versions and checks. |
| `score` | Checks delivery and computes the shape score, without AI. | `score.json` with the F-score, precision and recall at each τ, and the renders of the result and the ground truth for the judges. |
| `judge` | The two judges score the looks of each set, 54 calls per round. | Per set in `judge/<task>/<n>/`: the images, the order of A, B and C, and every answer. Per run: `visual.json`. |
| `report` | Collects the scores of all runs. | `results/`: `results.md`, the summary card, `overview.png` (all objects in one image), the input images, turntables and close-ups, and the results block of this README. |

`score`, `judge` and `report` take all of `runs/`, or the runs folders you name. `judge` stops at the first failed call, such as a usage limit. Run it again later and it makes only the missing calls. `report` takes runs of one model, effort and time limit only, so different settings never mix. `--out` writes the report to another folder and leaves this README alone.

To add a task, make a folder `tasks/<name>/` with:

- `input/`: drawing images with an optional `notes.txt`, a `scan.glb`, or photos
- the ground truth and a `CREDITS` file
- `task.json` with `kind` (`drawing`, `scan` or `photos`), `reference` (the path of the ground truth in the folder) and, where needed, `input` (such as the overall size) and `pose` (where the front is)

Pack a file over 50 MB with `xz -9 -k` and add the unpacked file to `.gitignore`. Then run `python bench.py setup`, which unpacks it, checks the task and writes its cameras.

### Repository

```text
tasks/<name>/      task.json, input, ground truth, CREDITS, cameras
bench.py           setup, run, score, judge, report
prompts/           the prompt of every run
scoring/           F-score, renderer, judges, report
tests/             tests of the F-score and the prompt: python -m pytest
docker/            one container image per tool, the proxy
runs/              every run: prompt, the agent's code, scores, judge answers
results/           tables, summary card, overview, inputs, turntables, close-ups
```

## Citation

```text
@misc{moonomat2026agentic3d,
  title = {Agentic 3D Modeling Bench},
  author = {Moonomat},
  year = {2026},
  url = {https://github.com/moonomat/agentic-3d-modeling-bench}
}
```

## Licences

Code: Apache 2.0, see [LICENSE](LICENSE). Task models, drawings, scans and photos keep their own licences, listed in each task's `CREDITS` file. The cabinet and the villa are under CC BY-SA 4.0, so renders and results derived from them are shared under the same licence.
