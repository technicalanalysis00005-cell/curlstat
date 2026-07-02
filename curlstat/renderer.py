"""Render timing breakdown as terminal bar chart."""

import sys
from .timing import TimingResult

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"

BAR_WIDTH = 40


def status_color(code: int) -> str:
    if 200 <= code < 300:
        return GREEN
    elif 300 <= code < 400:
        return YELLOW
    else:
        return RED


def ms_label(seconds: float) -> str:
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.0f}us"
    elif seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    else:
        return f"{seconds:.2f}s"


def render_bar(result: TimingResult, file=sys.stdout) -> None:
    """Print a visual timing bar chart to the terminal."""
    sc = status_color(result.http_code)
    print(f"\n{sc}{BOLD}HTTP {result.http_code}{RESET} — {result.size_human}", file=file)

    # Find max phase time for scaling
    max_time = max((p.seconds for p in result.phases), default=0)
    if max_time == 0:
        max_time = 1  # avoid division by zero

    label_width = max(len(p.label) for p in result.phases)

    for phase in result.phases:
        filled = int((phase.seconds / max_time) * BAR_WIDTH) if max_time > 0 else 0
        filled = min(filled, BAR_WIDTH)
        empty = BAR_WIDTH - filled
        bar = f"{'█' * filled}{'░' * empty}"
        time_str = ms_label(phase.seconds)
        print(
            f"  {phase.label:<{label_width}}  {phase.color}{bar}{RESET}  {DIM}{time_str}{RESET}",
            file=file,
        )

    # Separator
    print(f"  {'─' * (label_width + 2 + BAR_WIDTH + 2 + 10)}", file=file)

    # Total
    total_bar = "█" * BAR_WIDTH
    print(
        f"  {'Total':<{label_width}}  {BOLD}{total_bar}{RESET}  {BOLD}{ms_label(result.total)}{RESET}",
        file=file,
    )
    print(file=file)


def render_json(result: TimingResult) -> str:
    """Return machine-readable JSON output."""
    import json
    data = {
        "url": result.url,
        "http_code": result.http_code,
        "total_ms": round(result.total * 1000, 2),
        "size_bytes": int(result.size_bytes),
        "phases": {},
    }
    for p in result.phases:
        key = p.label.lower().replace(" ", "_")
        data["phases"][key + "_ms"] = round(p.seconds * 1000, 2)
    return json.dumps(data, indent=2)
