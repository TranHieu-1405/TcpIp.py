"""Check DNS, TCP, TLS, and HTTP connectivity for one website."""

from __future__ import annotations

import argparse
import http.client
import json
import socket
import ssl
from typing import Any
from urllib.parse import urlsplit


def parse_target(target: str) -> tuple[str, str, str, int]:
    """Return the normalized URL, scheme, host, and port for a website URL."""
    normalized = target if "://" in target else f"https://{target}"
    parsed = urlsplit(normalized)
    scheme = parsed.scheme.lower()

    if scheme not in {"http", "https"}:
        raise ValueError("Only http:// and https:// URLs are supported.")
    if not parsed.hostname:
        raise ValueError("The URL must include a website hostname.")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URLs containing usernames or passwords are not supported.")

    try:
        parsed_port = parsed.port
    except ValueError as exc:
        raise ValueError(f"Invalid URL port: {exc}") from exc
    port = parsed_port if parsed_port is not None else (443 if scheme == "https" else 80)

    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"
    normalized = f"{scheme}://{parsed.netloc}{path}"
    return normalized, scheme, parsed.hostname, port


def analyze_website(target: str, timeout: float = 5.0) -> dict[str, Any]:
    """Perform DNS lookup, one TCP connection check, and one HTTP HEAD request."""
    normalized, scheme, hostname, port = parse_target(target)
    result: dict[str, Any] = {
        "url": normalized,
        "hostname": hostname,
        "port": port,
        "dns": {"addresses": [], "error": None},
        "tcp": {"connected": False, "peer": None, "error": None},
        "tls": None,
        "http": {"status": None, "reason": None, "error": None},
    }

    try:
        records = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
        result["dns"]["addresses"] = sorted({record[4][0] for record in records})
    except socket.gaierror as exc:
        result["dns"]["error"] = str(exc)
        result["tcp"]["error"] = "Skipped because DNS lookup failed."
        result["http"]["error"] = "Skipped because DNS lookup failed."
        if scheme == "https":
            result["tls"] = {"error": "Skipped because DNS lookup failed."}
        return result

    try:
        with socket.create_connection((hostname, port), timeout=timeout) as connection:
            result["tcp"]["connected"] = True
            result["tcp"]["peer"] = connection.getpeername()[0]
    except (OSError, TimeoutError) as exc:
        result["tcp"]["error"] = str(exc)

    if scheme == "https":
        result["tls"] = {"version": None, "cipher": None, "certificate": None, "error": None}

    connection_class = (
        http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
    )
    connection = connection_class(hostname, port, timeout=timeout)
    try:
        connection.connect()
        if scheme == "https":
            tls_socket = connection.sock
            if tls_socket is None:
                raise ssl.SSLError("TLS connection did not expose a socket.")
            certificate = tls_socket.getpeercert()
            result["tls"].update(
                {
                    "version": tls_socket.version(),
                    "cipher": tls_socket.cipher()[0] if tls_socket.cipher() else None,
                    "certificate": {
                        "subject": certificate.get("subject"),
                        "issuer": certificate.get("issuer"),
                        "not_after": certificate.get("notAfter"),
                    },
                }
            )

        parsed = urlsplit(normalized)
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        connection.request("HEAD", path, headers={"User-Agent": "TcpIp-check/1.0"})
        response = connection.getresponse()
        result["http"]["status"] = response.status
        result["http"]["reason"] = response.reason
        response.close()
    except (OSError, TimeoutError, ssl.SSLError, http.client.HTTPException) as exc:
        if scheme == "https" and result["tls"]["version"] is None:
            result["tls"]["error"] = str(exc)
        result["http"]["error"] = str(exc)
    finally:
        connection.close()

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check DNS, TCP, TLS, and HTTP connectivity for one website."
    )
    parser.add_argument("url", help="Website URL or hostname (HTTPS is assumed if omitted)")
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="Connection timeout in seconds (default: 5)",
    )
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero.")

    try:
        report = analyze_website(args.url, timeout=args.timeout)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()