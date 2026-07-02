"""Parse curl write-out JSON and compute timing phases."""

import json
from dataclasses import dataclass

CURL_WRITE_OUT_TEMPLATE = json.dumps({
    "url_effective": "%{url_effective}",
    "http_code": %{http_code},
    "time_namelookup": %{time_namelookup},
    "time_connect": %{time_connect},
    "time_appconnect": %{time_appconnect},
    "time_starttransfer": %{time_starttransfer},
    "time_total": %{time_total},
    "size_download": %{size_download},
    "speed_download": %{speed_download},
    "ssl_verify_result": %{ssl_verify_result},
    "num_redirects": %{num_redirects},
    "redirect_url": "%{redirect_url}"
})


@dataclass
class TimingPhase:
    """A single timing phase with label, duration in seconds, and color."""
    label: str
    seconds: float
    color: str  # ANSI color code


@dataclass
class TimingResult:
    """Complete timing breakdown for an HTTP request."""
    url: str
    http_code: int
    phases: list  # list of TimingPhase
    total: float
    size_bytes: float
    speed_bps: float
    redirects: int
    is_https: bool

    @property
    def size_human(self) -> str:
        b = self.size_bytes
        if b < 1024:
            return f"{b:.0f} B"
        elif b < 1024 * 1024:
            return f"{b / 1024:.1f} KB"
        else:
            return f"{b / (1024 * 1024):.1f} MB"


def parse_curl_output(raw: str) -> dict:
    """Parse curl write-out JSON output."""
    # curl may prepend non-JSON output; find the JSON block
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(f"No JSON found in curl output:\n{raw[:500]}")
    return json.loads(raw[start:end])


def compute_phases(data: dict) -> TimingResult:
    """Compute timing phases from curl timing data."""
    is_https = data.get("ssl_verify_result", -1) >= 0 and data.get("time_appconnect", 0) > 0

    # Phase durations (in seconds)
    dns = data["time_namelookup"]
    tcp = data["time_connect"] - data["time_namelookup"]

    if is_https and data["time_appconnect"] > 0:
        tls = data["time_appconnect"] - data["time_connect"]
        ttfb = data["time_starttransfer"] - data["time_appconnect"]
    else:
        tls = 0
        ttfb = data["time_starttransfer"] - data["time_connect"]

    transfer = data["time_total"] - data["time_starttransfer"]

    phases = [
        TimingPhase("DNS Lookup", max(dns, 0), "\033[96m"),       # cyan
        TimingPhase("TCP Connect", max(tcp, 0), "\033[92m"),      # green
    ]
    if is_https:
        phases.append(TimingPhase("TLS Handshake", max(tls, 0), "\033[93m"))  # yellow
    phases.extend([
        TimingPhase("TTFB", max(ttfb, 0), "\033[95m"),           # magenta
        TimingPhase("Transfer", max(transfer, 0), "\033[94m"),    # blue
    ])

    return TimingResult(
        url=data.get("url_effective", ""),
        http_code=int(data.get("http_code", 0)),
        phases=phases,
        total=data["time_total"],
        size_bytes=data.get("size_download", 0),
        speed_bps=data.get("speed_download", 0),
        redirects=int(data.get("num_redirects", 0)),
        is_https=is_https,
    )
