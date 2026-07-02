"""Tests for curlstat timing parser."""

import json
import unittest
from curlstat.timing import parse_curl_output, compute_phases


SAMPLE_HTTPS = json.dumps({
    "url_effective": "https://example.com",
    "http_code": 200,
    "time_namelookup": 0.012,
    "time_connect": 0.040,
    "time_appconnect": 0.085,
    "time_starttransfer": 0.267,
    "time_total": 0.275,
    "size_download": 25432,
    "speed_download": 92480,
    "ssl_verify_result": 0,
    "num_redirects": 0,
    "redirect_url": ""
})

SAMPLE_HTTP = json.dumps({
    "url_effective": "http://example.com",
    "http_code": 301,
    "time_namelookup": 0.005,
    "time_connect": 0.022,
    "time_appconnect": 0.0,
    "time_starttransfer": 0.150,
    "time_total": 0.155,
    "size_download": 300,
    "speed_download": 1935,
    "ssl_verify_result": 0,
    "num_redirects": 0,
    "redirect_url": "https://example.com"
})


class TestTimingParser(unittest.TestCase):

    def test_parse_https(self):
        data = parse_curl_output(SAMPLE_HTTPS)
        self.assertEqual(data["http_code"], 200)
        self.assertAlmostEqual(data["time_total"], 0.275)

    def test_compute_phases_https(self):
        data = parse_curl_output(SAMPLE_HTTPS)
        result = compute_phases(data)
        self.assertTrue(result.is_https)
        self.assertEqual(len(result.phases), 5)  # DNS, TCP, TLS, TTFB, Transfer
        self.assertEqual(result.http_code, 200)
        self.assertAlmostEqual(result.total, 0.275)

    def test_compute_phases_http(self):
        data = parse_curl_output(SAMPLE_HTTP)
        result = compute_phases(data)
        self.assertFalse(result.is_https)
        self.assertEqual(len(result.phases), 4)  # DNS, TCP, TTFB, Transfer (no TLS)

    def test_phase_durations_positive(self):
        data = parse_curl_output(SAMPLE_HTTPS)
        result = compute_phases(data)
        for phase in result.phases:
            self.assertGreaterEqual(phase.seconds, 0)

    def test_size_human(self):
        data = parse_curl_output(SAMPLE_HTTPS)
        result = compute_phases(data)
        self.assertIn("KB", result.size_human)

    def test_parse_with_prefix(self):
        """Test parsing when curl output has non-JSON prefix."""
        prefixed = "some noise\n" + SAMPLE_HTTPS
        data = parse_curl_output(prefixed)
        self.assertEqual(data["http_code"], 200)


class TestRenderer(unittest.TestCase):

    def test_render_bar_no_crash(self):
        from io import StringIO
        from curlstat.renderer import render_bar
        data = parse_curl_output(SAMPLE_HTTPS)
        result = compute_phases(data)
        buf = StringIO()
        render_bar(result, file=buf)
        output = buf.getvalue()
        self.assertIn("HTTP 200", output)
        self.assertIn("Total", output)

    def test_render_json_valid(self):
        from curlstat.renderer import render_json
        data = parse_curl_output(SAMPLE_HTTPS)
        result = compute_phases(data)
        json_str = render_json(result)
        parsed = json.loads(json_str)
        self.assertEqual(parsed["http_code"], 200)
        self.assertIn("phases", parsed)


if __name__ == "__main__":
    unittest.main()
