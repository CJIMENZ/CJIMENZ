"""A small offline workroom. Only the parent updates the transcript and ledger."""

import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import subprocess
import sys
import time


BRIEF = "Find a covered venue for eight guests."
REPLY_LIMIT = 96
INPUT_RATE = 1
OUTPUT_RATE = 3


def plan(number: int, context: str) -> str:
    previous = f"{number - 1}/check "
    notes = context.splitlines()
    if (previous + "Pavilion lacks cover." in notes
            or previous + "Hall approved. Roof and ten seats." in notes):
        return "Hall"
    return "Pavilion"


def check(number: int, context: str) -> str:
    notes = context.splitlines()
    if f"{number}/plan Hall" in notes:
        return "Hall approved. Roof and ten seats."
    if f"{number}/plan Pavilion" in notes:
        return "Pavilion lacks cover."
    return "Proposal missing."


def record(number: int, context: str) -> str:
    notes = context.splitlines()
    if f"{number}/check Hall approved. Roof and ten seats." in notes:
        return "Recommend the hall."
    if f"{number}/check Pavilion lacks cover." in notes:
        return "Request a covered alternative."
    return "Hold for review."


AGENTS = {"plan": plan, "check": check, "record": record}


@dataclass(frozen=True)
class Limits:
    rounds: int = 2
    attempts: int = 6
    context: int = 240
    credits: int = 2400
    seconds: float = 1.0

    def __post_init__(self):
        for name, low, high in (
            ("rounds", 1, 100),
            ("attempts", 1, 300),
            ("context", len(BRIEF), 4096),
            ("credits", 1, 2_000_000),
        ):
            value = getattr(self, name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"{name} must be an integer from {low} to {high}")
        if (type(self.seconds) not in (int, float)
                or not math.isfinite(self.seconds) or not 0 < self.seconds <= 60):
            raise ValueError("seconds must be greater than 0 and at most 60")


def compact(notes: list[str], limit: int) -> str:
    """Pin the brief, then take the longest suffix of complete notes that fits."""
    if limit < len(BRIEF):
        raise ValueError("context too small for the brief")
    remaining = limit - len(BRIEF)
    selected = []
    for note in reversed(notes):
        remaining -= len(note) + 1  # include the newline
        if remaining < 0:
            break
        selected.append(note)
    return "\n".join([BRIEF, *reversed(selected)])


def invoke(name: str, number: int, context: str, seconds: float,
           stall: bool) -> tuple[str, str]:
    """Run one trusted, direct child. subprocess.run kills and waits on timeout."""
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()),
               "_turn", name, str(number), "stall" if stall else "run"]
    try:
        result = subprocess.run(
            command, input=context.encode("utf-8"), stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, check=True, timeout=seconds,
        )
        reply = result.stdout.decode("utf-8")
    except subprocess.TimeoutExpired:
        return "timeout", ""
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        return "error", ""
    if not reply.strip() or len(reply) > REPLY_LIMIT or not reply.isprintable():
        return "invalid", ""
    return "ok", reply


def run(limits: Limits = Limits(), stuck: str | None = None) -> dict:
    """Run in registration order. Retire a failed role for this run only."""
    if stuck is not None and stuck not in AGENTS:
        raise ValueError("unknown role")
    notes, events = [], []
    retired = set()
    spent = 0

    def report(reason):
        return {
            "stop": reason,
            "limits": asdict(limits),
            "attempts": len(events),
            "credits_used": spent,
            "credits_left": limits.credits - spent,
            "external_calls": 0,
            "service_fees_usd": 0,
            "retired": sorted(retired),
            "events": events,
        }

    for number in range(1, limits.rounds + 1):
        for name in AGENTS:
            if name in retired:
                continue
            if len(events) >= limits.attempts:
                return report("attempt_limit")
            context = compact(notes, limits.context)
            charge = INPUT_RATE * len(context)
            if spent + charge + OUTPUT_RATE * REPLY_LIMIT > limits.credits:
                return report("credit_limit")
            started = time.monotonic()
            status, reply = invoke(name, number, context, limits.seconds, name == stuck)
            elapsed = round(1000 * (time.monotonic() - started))
            if status == "ok":
                notes.append(f"{number}/{name} {reply}")
            else:
                retired.add(name)
            charge += OUTPUT_RATE * len(reply)
            spent += charge
            events.append({
                "round": number, "role": name, "status": status, "reply": reply,
                "input_chars": len(context), "output_chars": len(reply),
                "credits": charge, "elapsed_ms": elapsed,
            })
        if len(retired) == len(AGENTS):
            return report("no_agents")
    return report("round_limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=Limits.rounds)
    parser.add_argument("--attempts", type=int, default=Limits.attempts)
    parser.add_argument("--context", type=int, default=Limits.context)
    parser.add_argument("--credits", type=int, default=Limits.credits)
    parser.add_argument("--seconds", type=float, default=Limits.seconds)
    parser.add_argument("--stuck", choices=AGENTS, help="simulate a stalled role")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args()
    try:
        limits = Limits(args.rounds, args.attempts, args.context, args.credits, args.seconds)
    except ValueError as exc:
        parser.error(str(exc))
    report = run(limits, args.stuck)
    if args.json:
        print(json.dumps(report, indent=2))
        return
    print(BRIEF)
    for turn in report["events"]:
        print(f"{turn['round']}/{turn['role']:<6}  {turn['reply'] or turn['status']:<35}"
              f" {turn['credits']:>4} credits  {turn['elapsed_ms']:>4} ms")
    print(f"{report['stop']} | {report['attempts']} attempts | "
          f"{report['credits_used']}/{limits.credits} credits | "
          f"service fees ${report['service_fees_usd']:.2f}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["_turn"]:
        _, _, role, current, mode = sys.argv
        if mode == "stall":
            time.sleep(120)  # longer than every permitted turn deadline
        view = sys.stdin.buffer.read().decode("utf-8")
        answer = AGENTS[role](int(current), view)
        if len(answer) > REPLY_LIMIT:
            raise ValueError("reply too long")
        sys.stdout.buffer.write(answer.encode("utf-8"))
    else:
        main()
