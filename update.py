#!/usr/bin/env python3
"""Regenerates bucket/codelens.json from the latest codelens GitHub release."""
import json, subprocess, urllib.request

REPO = "Siddhant-Kashyap/codelens"

release = json.loads(subprocess.run(
    ["gh", "api", f"repos/{REPO}/releases/latest"], check=True, capture_output=True, text=True
).stdout)
tag = release["tag_name"]
sums_url = next(a["browser_download_url"] for a in release["assets"] if a["name"] == "SHA256SUMS.txt")
sums = dict(
    (name.lstrip("*"), digest)
    for digest, name in (l.split() for l in urllib.request.urlopen(sums_url, timeout=60).read().decode().splitlines())
)
name = f"codelens-{tag}-windows-x86_64"
manifest = {
    "version": tag.lstrip("v"),
    "description": "Fast, read-first code viewer for reviewing what AI agents change",
    "homepage": f"https://github.com/{REPO}",
    "license": "MIT|Apache-2.0",
    "architecture": {
        "64bit": {
            "url": f"https://github.com/{REPO}/releases/download/{tag}/{name}.zip",
            "hash": sums[f"{name}.zip"],
            "extract_dir": name,
        }
    },
    "bin": "codelens.exe",
    "shortcuts": [["codelens.exe", "codelens"]],
    "checkver": "github",
    "autoupdate": {
        "architecture": {
            "64bit": {
                "url": f"https://github.com/{REPO}/releases/download/v$version/codelens-v$version-windows-x86_64.zip",
                "extract_dir": "codelens-v$version-windows-x86_64",
            }
        },
        "hash": {"url": f"https://github.com/{REPO}/releases/download/v$version/SHA256SUMS.txt"},
    },
}
with open("bucket/codelens.json", "w") as f:
    json.dump(manifest, f, indent=4)
    f.write("\n")
print(f"codelens {manifest['version']}")
