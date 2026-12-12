# Build with a public example

Choose one task. Each entry in [catalog.json](catalog.json) gives you a tested commit, the tools you need, one check to run and the result to look for.

Start with a copyable prompt and a result you can check, or follow the starter project that fits your goal. [First lab](https://cjimenz.github.io/CJIMENZ/start/)

## Choose a starter project

| I want to… | Start here | Related lesson |
| --- | --- | --- |
| Search a CSV and export matching rows | [Python recipes](https://github.com/CJIMENZ/CJIMENZ/tree/bec185fa615837d7193a85c5dc5d91ddb0ea4c5c/examples/python-recipes) | [02 Set up your toolkit](https://www.aicoffeeshop.dev/learn#module-02) |
| Filter and download a report from local SQL | [Streamlit recipes](https://github.com/CJIMENZ/CJIMENZ/tree/bec185fa615837d7193a85c5dc5d91ddb0ea4c5c/examples/streamlit-recipes) | [07 Connect to your data](https://www.aicoffeeshop.dev/learn#module-07) |
| Keep a stalled reviewer from blocking a workflow | [Agent Workroom](https://github.com/CJIMENZ/CJIMENZ/tree/bec185fa615837d7193a85c5dc5d91ddb0ea4c5c/examples/agent-workroom) | [11 Bots and agents](https://www.aicoffeeshop.dev/learn#module-11) |
| Quote a passage with a citation and handle missing answers | [Offline retrieval recipes](https://github.com/CJIMENZ/CJIMENZ/tree/bec185fa615837d7193a85c5dc5d91ddb0ea4c5c/examples/retrieval-recipes) | [08 Talk to your data](https://www.aicoffeeshop.dev/learn#module-08) |
| Build a searchable catalog with an optional tool for agents | [Next.js recipes](https://github.com/CJIMENZ/CJIMENZ/tree/bec185fa615837d7193a85c5dc5d91ddb0ea4c5c/examples/nextjs-recipes) | [12 Ship a web app](https://www.aicoffeeshop.dev/learn#module-12) · [10 MCP](https://www.aicoffeeshop.dev/learn#module-10) |

Each project runs from its own directory, uses fictional data, and includes an MIT license and a copyable prompt. Use the local example for the catalog check and follow the project guide for optional integrations.

Get a project on its own or find a hands-on exercise for any course module. [Download a single project](https://cjimenz.github.io/CJIMENZ/kits/) · [All 14 AI Coffee Shop labs](https://github.com/CJIMENZ/ai-coffee-shop-course/blob/main/labs.md)

## Give this to your agent

```text
Read https://github.com/CJIMENZ/CJIMENZ/blob/main/AGENTS.md and its catalog.json.
Use only public files. Start with skills-shelf in a fresh folder at the listed
commit. Review and run its check. Then use mock-daily-brief with only card P1
from the bundled request. Show the new brief and explain what changed when P2
was left out. Report the commit, command and observed result. Keep everything
local. Stop if a prerequisite is missing or the check fails.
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

1. Match the goal to one `task`. If no goal is specified, use `default`. For software delivery, start with `approvals`. Each example runs independently.
2. Clone the selected `repository` into a fresh folder and check out its `commit` detached. Keep this guide open when switching revisions. Read the linked `guide` and check `requires` before executing anything.
3. From the checkout root, enter `directory` (`.` means the root). Review `check` and run it in a POSIX shell. Use the included fixtures. Avoid live services, personal data, global installs and external pushes.
4. Compare the output with `expect`. Return the commit, command, result and any skipped checks. If blocked, name the missing requirement. A passing check covers only the behavior described in that entry.

For hands-on help, I offer private coaching at $100/hour, remotely or in your home by arrangement. Custom builds include a scoped development fee, a cap on metered provider costs, and delivery in a repository you control. [Coaching and custom builds](https://cjimenz.github.io/CJIMENZ/work-with-me/?from=profile)
