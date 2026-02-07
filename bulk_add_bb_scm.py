#!/usr/bin/env python3
"""Bulk-add Bitbucket Data Center SCM configs to Semgrep"""

import os
import sys
import yaml
import requests

SEMGREP_API_BASE = "https://semgrep.dev/api/scm/deployments"
SEMGREP_API_TOKEN = os.environ.get("SEMGREP_API_TOKEN", "REPLACE_ME")
SEMGREP_DEPLOYMENT_ID = os.environ.get("SEMGREP_DEPLOYMENT_ID", "72701")
BITBUCKET_URL = os.environ.get("BITBUCKET_URL", "https://bitbucket.example.com")
BITBUCKET_TOKEN = os.environ.get("BITBUCKET_TOKEN", "REPLACE_ME")


def load_bitbucket_keys(path: str) -> list[str]:
    with open(path) as f:
        data = yaml.safe_load(f)
    keys = data.get("bitbucket_project_keys", [])
    if not keys:
        print("No bitbucket_project_keys found in YAML file.")
        sys.exit(1)
    return keys


def create_scm_config(project_key: str) -> None:
    url = f"{SEMGREP_API_BASE}/{SEMGREP_DEPLOYMENT_ID}/configs"
    headers = {
        "accept": "application/json",
        "authorization": f"Bearer {SEMGREP_API_TOKEN}",
        "content-type": "application/json",
    }
    payload = {
        "type": "SCM_TYPE_BITBUCKET_DATACENTER",
        "namespace": project_key,
        "baseUrl": BITBUCKET_URL,
        "accessToken": BITBUCKET_TOKEN,
    }

    resp = requests.post(url, headers=headers, json=payload)

    if resp.ok:
        print(f"[OK]   Created ScmConfig for project key: {project_key}")
    else:
        print(
            f"[FAIL] Failed to create ScmConfig for project key: {project_key} "
            f"— {resp.status_code} {resp.text}"
        )


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <bitbucket_project_keys.yaml>")
        sys.exit(1)

    keys = load_bitbucket_keys(sys.argv[1])
    print(f"Loaded {len(keys)} Bitbucket project key(s). Creating SCM configs...\n")

    for key in keys:
        create_scm_config(key)

    print("\nDone.")


if __name__ == "__main__":
    main()
