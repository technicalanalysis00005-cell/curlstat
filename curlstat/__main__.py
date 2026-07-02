"""curlstat CLI — HTTP timing breakdown."""

import argparse
import subprocess
import sys
import shutil

from .timing import CURL_WRITE_OUT_TEMPLATE, parse_curl_output, compute_phases
from .renderer import render_bar, render_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="curlstat",
        description="Show HTTP connection timing breakdown as a visual bar chart.",
    )
    parser.add_argument("url", help="URL to request")
    parser.add_argument("-X", "--request", default=None, help="HTTP method (GET, POST, etc.)")
    parser.add_argument("-H", "--header", action="append", default=[], dest="headers",
                        help="Custom header (can be repeated)")
    parser.add_argument("-d", "--data", default=None, help="Request body data")
    parser.add_argument("-L", "--location", action="store_true", help="Follow redirects")
    parser.add_argument("-k", "--insecure", action="store_true", help="Skip TLS verification")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show raw curl output")
    parser.add_argument("--json", action="store_true", dest="json_output",
                        help="Output in JSON format (machine-readable)")
    parser.add_argument("--connect-timeout", type=int, default=30,
                        help="Connection timeout in seconds (default: 30)")
    parser.add_argument("--max-time", type=int, default=0,
                        help="Max total time in seconds (0 = no limit)")
    parser.add_argument("-V", "--version", action="version", version="curlstat 1.0.0")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Find curl
    curl = shutil.which("curl")
    if not curl:
        print("ERROR: curl not found in PATH", file=sys.stderr)
        return 1

    # Build curl command
    cmd = [curl, "-s", "-o", "/dev/null"]

    # Write-out template via temp file (avoids shell escaping issues)
    import tempfile, os
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tf:
        tf.write(CURL_WRITE_OUT_TEMPLATE)
        write_out_file = tf.name
    cmd.extend(["-w", f"@{write_out_file}"])

    if args.request:
        cmd.extend(["-X", args.request])
    for h in args.headers:
        cmd.extend(["-H", h])
    if args.data:
        cmd.extend(["-d", args.data])
    if args.location:
        cmd.append("-L")
    if args.insecure:
        cmd.append("-k")
    if args.connect_timeout:
        cmd.extend(["--connect-timeout", str(args.connect_timeout)])
    if args.max_time:
        cmd.extend(["--max-time", str(args.max_time)])

    cmd.append(args.url)

    if args.verbose:
        print(f"$ {' '.join(cmd)}", file=sys.stderr)

    # Run curl
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        print("ERROR: curl timed out after 120s", file=sys.stderr)
        os.unlink(write_out_file)
        return 2
    finally:
        try:
            os.unlink(write_out_file)
        except OSError:
            pass

    if result.returncode != 0:
        print(f"ERROR: curl exited with code {result.returncode}", file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return result.returncode

    raw = result.stdout
    if args.verbose:
        print(f"\nRaw curl output:\n{raw}", file=sys.stderr)

    # Parse and render
    try:
        data = parse_curl_output(raw)
        timing = compute_phases(data)
    except (ValueError, KeyError) as e:
        print(f"ERROR: Failed to parse curl output: {e}", file=sys.stderr)
        return 3

    if args.json_output:
        print(render_json(timing))
    else:
        render_bar(timing)

    return 0


if __name__ == "__main__":
    sys.exit(main())
