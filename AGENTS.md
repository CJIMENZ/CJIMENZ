# Build with a public example

Match the task to a kit before writing code. Use [the catalog](https://github.com/CJIMENZ/CJIMENZ/blob/main/catalog.json) to find the pinned commit, prerequisites, and check for the kit you choose.

## Find a kit for your task

| Task | Catalog entry | Related lesson |
| --- | --- | --- |
| Search local notes or text files offline, quote a passage, and cite its file and lines | [`retrieval-recipes`](https://github.com/CJIMENZ/retrieval-recipes/tree/206cdc948eb738201c19635d701ed2f25f4daad6) | [08 Talk to your data](https://www.aicoffeeshop.dev/learn#module-08) |
| Search a CSV and export matching rows | [`python-recipes`](https://github.com/CJIMENZ/python-recipes/tree/1e582dc13a37299af10d682310303a4b8488b43a) | [02 Set up your toolkit](https://www.aicoffeeshop.dev/learn#module-02) |
| Filter a local SQL report and download the result | [`streamlit-recipes`](https://github.com/CJIMENZ/streamlit-recipes/tree/148fb32194f096d68dd9ddaeb5ca272db81a24ff) | [07 Connect to your data](https://www.aicoffeeshop.dev/learn#module-07) |
| See how a workflow handles a stalled agent | [`agent-workroom`](https://github.com/CJIMENZ/agent-workroom/tree/eb7dff30beea2189d247d670fe683a4ebad881e1) | [11 Bots and agents](https://www.aicoffeeshop.dev/learn#module-11) |
| Build a Next.js catalog with an optional MCP search tool | [`nextjs-recipes`](https://github.com/CJIMENZ/nextjs-recipes/tree/9958ea58c3ddc568837874c56389247b8866f7d0) | [12 Ship a web app](https://www.aicoffeeshop.dev/learn#module-12) · [10 MCP](https://www.aicoffeeshop.dev/learn#module-10) |

Each project runs from its own directory, uses fictional data, and includes an MIT license and a copyable prompt. Use the local example for the catalog check and follow the project guide for optional integrations.

Download a kit or follow a guided exercise. [Download one kit](https://cjimenz.github.io/CJIMENZ/kits/) · [First lab](https://cjimenz.github.io/CJIMENZ/start/) · [All 14 AI Coffee Shop labs](https://github.com/CJIMENZ/ai-coffee-shop-course/blob/main/labs.md)

## Give this to your agent

```text
My task is [describe what you want to do]. Read these two files.
https://raw.githubusercontent.com/CJIMENZ/CJIMENZ/main/catalog.json
https://raw.githubusercontent.com/CJIMENZ/CJIMENZ/main/AGENTS.md

Choose the catalog entry that matches my task. Use the existing kit before
writing code. Read its guide, check out its pinned commit, and run its check
from the listed directory. Vary one sample input and show what changed.
Report the kit, commit, command, and actual result.
```

## Try it yourself

Use Git and Python 3.8+ in a new working directory. Once you have the checkout, the example runs offline.

```sh
git clone https://github.com/CJIMENZ/skills-shelf.git
cd skills-shelf
git checkout --detach c1a7512d654a69b1383f083fc00bcfe89e201052
python3 tests/check_examples.py
```

Look for `Passed: skill entrypoints, local links, storyboard timing and brief evidence.` The checker tests the bundled examples. For the variation, open the [print-room request](https://github.com/CJIMENZ/skills-shelf/blob/c1a7512d654a69b1383f083fc00bcfe89e201052/skills/mock-daily-brief/examples/request.md) and use the [skill](https://github.com/CJIMENZ/skills-shelf/blob/c1a7512d654a69b1383f083fc00bcfe89e201052/skills/mock-daily-brief/SKILL.md). With only P1 selected, the review time should be tentative at 10:00. Only P2 confirms the change to 11:30.

## Try a software workflow

Start with the `approvals` entry in the catalog. In the [workflow tests](https://github.com/CJIMENZ/codezilla-workflow-core/blob/main/tests/unit/workflow-service.test.ts), find what happens when someone edits a spec after approval. Use Node.js 22+ and npm to run `npm ci && npm run verify` in that checkout. All 11 tests should pass.

For a local model client, use `local-chat` in its own checkout. Run `python3 -m unittest -v` with Python 3.10+. The [stand-in server](https://github.com/CJIMENZ/ollama-local-workflows/blob/main/test_chat.py) streams text in pieces, and simulates incomplete replies. Check that the last complete conversation survives. The nine tests need no model or API key.

## Explore more public examples

| I want to… | Start here | Related lesson |
| --- | --- | --- |
| Write a sourced brief or time a storyboard | [Skills Shelf](https://github.com/CJIMENZ/skills-shelf) · original examples | [05 Skills](https://www.aicoffeeshop.dev/learn#module-05) |
| Test an approval before and after a spec changes | [Codezilla workflow core](https://github.com/CJIMENZ/codezilla-workflow-core) | [11 Bots and agents](https://www.aicoffeeshop.dev/learn#module-11) |
| Let an agent draft a website edit for human review | [Nonprofit starter](https://github.com/CJIMENZ/agent-first-nonprofit-starter) | [10 MCP](https://www.aicoffeeshop.dev/learn#module-10) |
| Test chat streaming and failure recovery without a model | [Ollama local workflows](https://github.com/CJIMENZ/ollama-local-workflows) | [11 Bots and agents](https://www.aicoffeeshop.dev/learn#module-11) |
| Render a 12-second story and check its captions | [Content Factory](https://github.com/CJIMENZ/content-factory) | — |
| Protect a saved transcript from an accidental overwrite | [CPU transcript recovery](https://github.com/CJIMENZ/cpu-transcript-recovery) | — |
| Work through the lessons in order | [AI Coffee Shop course](https://github.com/CJIMENZ/ai-coffee-shop-course) | [00 The method](https://www.aicoffeeshop.dev/learn#module-00) |
| Browse engineering skills such as test-driven development | [skills](https://github.com/CJIMENZ/skills) · fork of [mattpocock/skills](https://github.com/mattpocock/skills) | [05 Skills](https://www.aicoffeeshop.dev/learn#module-05) |

These repositories list MIT licenses at the cataloged commits. Check each repository’s license and asset notes before reuse, including the [nonprofit photo credits](https://github.com/CJIMENZ/agent-first-nonprofit-starter/blob/main/fixtures/PROVENANCE.md).

### Two more demos to study

Neither repository below lists a license at the pinned commit. The catalog marks these entries `NOASSERTION`. Ask the rights holder before reusing or distributing the code.

- [Change Desk](examples/change-desk/README.md) follows a queued request to a local Git commit and a verified preview. Pair it with [06 Git and GitHub](https://www.aicoffeeshop.dev/learn#module-06).
- [Offline video generation](https://github.com/CJIMENZ/offline-video-generation/blob/main/docs/video-qc.md) checks local clips for timing and caption issues. Its test suite generates its own inputs.

## How to use the catalog

1. Match the goal to one `task`. For offline notes search and citations, use `retrieval-recipes`. For a software approval workflow, use `approvals`. Use `default` when no goal is specified. Each example runs independently.
2. Clone the selected `repository` into a fresh folder with `git clone` (omit `--depth`) so Git has the branch history. Check out the catalog's `commit` detached and verify `HEAD` matches the full SHA. Keep this guide open when switching revisions. Read the linked `guide` and check `requires` before running the kit.
3. From the checkout root, enter `directory` (`.` means the root). Review `check` and run it in a POSIX shell. Use the included fixtures. Avoid live services, personal data, global installs and external pushes.
4. Compare the output with `expect`. Return the commit, command, result and any skipped checks. If blocked, name the missing requirement. A passing check covers only the behavior described in that entry.

If you started with a shallow clone and Git can't find the pinned commit, set `commit` to the full SHA from the catalog. From inside the clone, fetch that commit directly, then check it out and verify it.

```sh
git fetch --depth 1 origin "$commit" &&
git checkout --detach "$commit" &&
test "$(git rev-parse HEAD)" = "$commit"
```

For example, clone the offline notes kit and verify its pin before running the bundled checks with Python 3.10 or later.

```sh
commit=206cdc948eb738201c19635d701ed2f25f4daad6
git clone https://github.com/CJIMENZ/retrieval-recipes.git &&
cd retrieval-recipes &&
git checkout --detach "$commit" &&
test "$(git rev-parse HEAD)" = "$commit" &&
python3 -B -m unittest -v &&
python3 -B evaluate.py
```

For hands-on help, I offer private coaching at $100/hour, remotely or in your home by arrangement. Custom builds include a scoped development fee, a cap on metered provider costs, and delivery in a repository you control. [Coaching and custom builds](https://cjimenz.github.io/CJIMENZ/work-with-me/?from=profile)
