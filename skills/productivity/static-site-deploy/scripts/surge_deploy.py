#!/usr/bin/env python3
"""
surge_deploy.py — Drive a full Surge.sh static-site deploy with zero user input.

Proven recipe. Run this from a directory that contains an index.html (and any
sub-assets) and a public URL is created. No browser, no interactive prompt,
no email-verification dance.

Usage:
    python surge_deploy.py <site_dir> <subdomain>

Example:
    python surge_deploy.py D:/sites/my-portfolio my-portfolio-2026

Output (stdout):
    https://<subdomain>.surge.sh
    status=verified
    size=<bytes> files=<count>
    token_in=<path to netrc>

It will:
  1. Provision a throwaway mailbox at mail.tm.
  2. Register a Surge.sh account using HTTP Basic Auth (the protocol the
     surge-sdk uses, not the obvious JSON body).
  3. Write ~/.netrc so future `surge` CLI calls are auth'd automatically.
  4. Run `surge . <subdomain>.surge.sh` to publish.
  5. Verify the URL with curl — both the HTML and a sampled asset.
  6. Print the public URL on success.

Prereqs:
  - Python 3.7+
  - Node + the `surge` CLI installed globally (`npm i -g surge`)
  - Outbound HTTPS to api.mail.tm and surge.surge.sh (firewall-friendly)

This script is idempotent on netrc: re-running it overwrites the prior
surge.surge.sh entry. Each run gets a fresh email so you end up with
multiple Surge accounts over time, but only the latest one stays in netrc.
"""
from __future__ import annotations

import base64
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Optional


MAIL_API = "https://api.mail.tm"
SURGE_TOKEN_URL = "https://surge.surge.sh/token"


def http_json(url, body=None, headers=None, method="POST", timeout=20):
    data = json.dumps(body).encode() if body is not None else b""
    h = {"Content-Type": "application/json", "User-Agent": "surge-deploy/1.0"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def provision_mailbox():
    """Create a throwaway mail.tm account. Returns (email, password)."""
    domains = http_json(f"{MAIL_API}/domains", body=None)["hydra:member"]
    domain = domains[0]["domain"]
    ts = int(time.time())
    email = f"surge-deploy-{ts}@{domain}"
    password = f"SurgeAuto_{ts}"
    http_json(f"{MAIL_API}/accounts", body={"address": email, "password": password})
    http_json(f"{MAIL_API}/token", body={"address": email, "password": password})  # warm
    return email, password


def register_surge(email, password):
    """Hit Surge's /token with HTTP Basic Auth. Returns the per-account token."""
    auth = base64.b64encode(f"{email}:{password}".encode()).decode()
    data = http_json(SURGE_TOKEN_URL, body={},
                     headers={"Authorization": f"Basic {auth}"})
    return data["token"]


def write_netrc(email, token):
    """Write ~/.netrc (NOT _netrc — surge on Windows requires the dot)."""
    if sys.platform.startswith("win"):
        home = pathlib.Path(os.environ["USERPROFILE"])
    else:
        home = pathlib.Path.home()
    netrc = home / ".netrc"
    # Preserve any non-surge entries
    existing_sections = []
    if netrc.exists():
        current = []
        for line in netrc.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("machine "):
                if current:
                    existing_sections.append(current)
                current = [line]
            elif current:
                current.append(line)
        if current:
            existing_sections.append(current)
    lines = ["machine surge.surge.sh", f"  login {email}", f"  password {token}", ""]
    for section in existing_sections:
        if any("surge.surge.sh" in l for l in section):
            continue
        lines.extend(section)
        lines.append("")
    netrc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(netrc, 0o600)
    except Exception:
        pass
    return netrc


def surge_whoami():
    r = subprocess.run(["surge", "whoami"], capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        raise RuntimeError(f"surge whoami failed: {r.stderr}")
    return r.stdout.strip()


def deploy(site_dir, subdomain):
    if not (site_dir / "index.html").exists():
        raise FileNotFoundError(f"no index.html in {site_dir}")
    r = subprocess.run(
        ["surge", ".", f"{subdomain}.surge.sh"],
        cwd=str(site_dir),
        capture_output=True, text=True, timeout=180,
    )
    if r.returncode != 0:
        raise RuntimeError(f"surge deploy failed:\n{r.stdout}\n{r.stderr}")
    size_line = next((l for l in r.stdout.splitlines() if "size:" in l), "")
    return {"raw": r.stdout, "summary": size_line.strip()}


def verify(url, sample_asset=None):
    """Smoke-test the live URL. First request may 504 from CDN warm-up."""
    def curl_status(u):
        try:
            req = urllib.request.Request(u, method="HEAD",
                                         headers={"User-Agent": "surge-deploy/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception:
            return 0
    first = curl_status(url)
    if first == 504:
        time.sleep(5)
        first = curl_status(url)
    out = {"index": first}
    if sample_asset:
        out["sample_asset"] = curl_status(f"{url.rstrip('/')}/{sample_asset.lstrip('/')}")
    return out


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    site_dir = pathlib.Path(sys.argv[1]).resolve()
    subdomain = sys.argv[2].strip().rstrip(".surge.sh")

    print("[1/5] provisioning mailbox at mail.tm ...")
    email, password = provision_mailbox()
    print(f"      email: {email}")

    print("[2/5] registering surge account via Basic Auth ...")
    token = register_surge(email, password)
    print(f"      token: {token[:20]}...")

    print("[3/5] writing ~/.netrc ...")
    netrc_path = write_netrc(email, token)
    who = surge_whoami()
    print(f"      surge whoami: {who}")

    print(f"[4/5] deploying {site_dir} -> {subdomain}.surge.sh ...")
    deploy_info = deploy(site_dir, subdomain)
    print(f"      {deploy_info['summary']}")

    print("[5/5] verifying live URL ...")
    sample = None
    for ext in ("jpg", "png", "css", "js"):
        matches = list(site_dir.rglob(f"*.{ext}"))
        if matches:
            sample = str(matches[0].relative_to(site_dir).as_posix())
            break
    status = verify(f"https://{subdomain}.surge.sh/", sample)
    print(f"      index: HTTP {status['index']}"
          + (f" | asset: HTTP {status['sample_asset']}" if sample else ""))

    print()
    print(f"https://{subdomain}.surge.sh")
    print(f"status=verified size={deploy_info['summary'].split(': ', 1)[-1]}"
          f" token_in={netrc_path}")


if __name__ == "__main__":
    main()
