# curlstat

A lightweight CLI tool that wraps `curl` to show detailed HTTP connection timing breakdowns as a visual bar chart in your terminal.

## Features

- **DNS resolution time** — how long the DNS lookup took
- **TCP connection time** — time to establish the TCP connection
- **TLS handshake time** (HTTPS only) — time for the TLS/SSL handshake
- **TTFB (Time To First Byte)** — server processing time
- **Content transfer time** — time to download the response body
- **Total time** — end-to-end request duration
- **Visual bar chart** — color-coded timing bars for quick diagnosis
- **Status code** — HTTP response status with color coding
- **Response size** — total bytes received

## Installation

```bash
pip install curlstat
```

Or run directly:

```bash
python -m curlstat https://example.com
```

## Usage

```bash
# Basic GET request
curlstat https://api.github.com

# POST with JSON body
curlstat -X POST -H "Content-Type: application/json" -d '{"key":"val"}' https://httpbin.org/post

# Follow redirects
curlstat -L https://github.com

# Custom headers
curlstat -H "Authorization: Bearer token123" https://api.example.com/data

# Verbose mode (show raw curl output)
curlstat -v https://example.com

# JSON output (machine-readable)
curlstat --json https://example.com
```

## Example Output

```
HTTP/1.1 200 OK — 24.7 KB

  DNS Lookup    ████░░░░░░░░░░░░░░░░░░░░░  12ms
  TCP Connect   ██████░░░░░░░░░░░░░░░░░░░  28ms
  TLS Handshake █████████░░░░░░░░░░░░░░░░  45ms
  TTFB          ████████████████░░░░░░░░░  182ms
  Transfer      ███░░░░░░░░░░░░░░░░░░░░░░  8ms
  ─────────────────────────────────────────────
  Total         ██████████████████████░░░  275ms
```

## How It Works

curlstat calls `curl` with the `-w` (write-out) flag to capture detailed timing metrics in JSON format. It parses the output and renders a color-coded bar chart in the terminal.

No dependencies beyond Python 3.7+ standard library — it shells out to `curl` which is available on virtually all systems.

## Timing Phases Explained

| Phase | Metric | What it measures |
|-------|--------|------------------|
| DNS Lookup | `time_namelookup` | Domain name resolution |
| TCP Connect | `time_connect` - `time_namelookup` | TCP handshake |
| TLS Handshake | `time_appconnect` - `time_connect` | SSL/TLS negotiation |
| TTFB | `time_starttransfer` - `time_appconnect` | Server processing + first byte |
| Transfer | `time_total` - `time_starttransfer` | Content download |

## License

MIT
