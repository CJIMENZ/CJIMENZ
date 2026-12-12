# Agent Workroom

Three local Python functions share a brief and a rolling transcript. The planner proposes a venue, the checker tests its suitability and the recorder prints a recommendation only with approval from the current round. The exercise uses invented venues and deterministic replies. It requires Python 3.10 or newer and the standard library. No model, installation, account or network connection is needed.

## Try it

Run these commands from this directory.

```sh
python -B workroom.py
python -B workroom.py --stuck check
python -B workroom.py --credits 400 --json
python -B -m unittest -v
```

| Run | What to look for |
| --- | --- |
| Default | The checker rejects the pavilion. In round two the planner switches to the hall and the recorder recommends it. Six turns use 963 credits. |
| Stuck checker | The checker deliberately sleeps for 120 seconds. With the default deadline its process is killed after about a second. Both rounds reach “Hold for review.” and the checker is attempted only once. |
| 400 credits | The planner uses 62 credits. The checker needs 342 to cover the input and reserve a full reply. The report ends with `credit_limit` and 338 credits left. |

## What stays bounded

The parent is the only writer. Before each turn it pins the brief, then adds the newest consecutive whole notes that fit, counting role labels, round numbers and newlines. An oversized newest note leaves only the brief. Each successful reply is one printable line of up to 96 characters. Errors and timeouts appear in the run report and never become conversation content. Every run starts empty.

| Option | Default | Effect |
| --- | ---: | --- |
| `--rounds` | 2 | Maximum passes through the roles, up to 100 |
| `--attempts` | 6 | Maximum worker launches including failures, up to 300 |
| `--context` | 240 | Input characters per turn, from the length of the brief to 4,096 |
| `--seconds` | 1 | Wait per worker, greater than zero and at most 60 seconds |
| `--credits` | 2400 | Work allowance for the run, up to 2,000,000 |
| `--stuck` | none | Simulate a stuck `plan`, `check` or `record` role |
| `--json` | off | Emit limits, stop reason, per-turn timing and usage, retired roles and totals |

Credits are fictional work units. Each attempt costs one credit per input character plus three per accepted output character. Before launching a worker, the parent checks that it can afford the input and all 96 possible output characters. A failed attempt costs its input only. A run can end with unspent credits if the next reply cannot be reserved. Service fees are $0 because the exercise makes zero external calls. These counts do not estimate token use, provider charges or electricity.

Each turn uses a fresh direct child process. Python's `subprocess.run` kills and waits for that child on timeout. The parent retires a failing role for the rest of the run and stops early if all roles fail. Process startup and cleanup can add time. Increase `--seconds` on a slow machine. The deadline applies per turn, with the number of launches bounded separately.

## Adapt the exercise

Keep the roles trusted, local and side-effect free. Edit the brief and the three functions together. They exchange exact phrases tagged with the current round and role. If you change those phrases, update both producers and consumers. Add tests for missing context and a failed reviewer. Each worker imports its own copy of the script, so register new roles in the source.

This is a teaching example with a single sequential room. It offers no sandbox, memory isolation guarantee, process-tree cleanup or hard cap on arbitrary worker output written directly to stdout. Keep workers free of subprocesses, remote services and direct output. A real service would need independent cancellation and actual metering. The JSON report includes the synthetic replies and stays on standard output.

## Try a smaller context

Run `python -B workroom.py --context 38`. The brief takes all 38 characters. The checker receives no proposal and both rounds end in **Hold for review.** Compare that with the timeout example. Here the checker responds promptly and still cannot approve a venue.

## Try this with a coding agent

> Read AGENTS.md and run `python -B -m unittest -v`. Add a fictional venue with a roof and only six seats. Make it an optional first proposal. Test that the checker rejects it for eight guests and the recorder withholds a recommendation. Preserve the default run, deadlines and credit accounting. Run the suite again and show both the new outcome and the result of `python -B workroom.py --stuck check`. Keep every role local and deterministic.

---

[MIT license](LICENSE) · [More lessons and coaching](https://cjimenz.github.io/CJIMENZ/start/)
