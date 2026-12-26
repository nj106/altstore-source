#!/usr/bin/env python3
"""Update NJCQ AltStore Source: SakuraMedia + GestaltX, stable releases only.

Each upstream is updated independently: a failure in one keeps its old entry
and does not block the other. Exit 0 unless every upstream failed.
"""
import json
import pathlib
import sys
import urllib.request

root = pathlib.Path(__file__).parent

UPSTREAMS = [
    # (bundleIdentifier, GitHub repo, minOSVersion)
    ("com.example.sakuramedia", "tinypinglite/sakuramedia", "15.0"),
    ("com.huami.gestultx", "huami1314/GestaltX", "26.0"),
]


def latest_stable_ipa(repo):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases?per_page=20",
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "njcq-altstore-source"},
    )
    releases = json.load(urllib.request.urlopen(req, timeout=30))
    for r in releases:
        if r["prerelease"] or r["draft"]:
            continue
        ipa = next((a for a in r["assets"] if a["name"].endswith(".ipa")), None)
        if not ipa:
            continue
        return r, ipa
    raise RuntimeError(f"no stable release with .ipa in {repo}")


def main():
    src = json.loads((root / "source.json").read_text())
    apps = {a["bundleIdentifier"]: a for a in src["apps"]}
    failures = 0
    for bundle_id, repo, min_os in UPSTREAMS:
        app = apps.get(bundle_id)
        if app is None:
            print(f"WARN {repo}: bundle {bundle_id} not in source.json, skipped",
                  file=sys.stderr)
            failures += 1
            continue
        try:
            r, ipa = latest_stable_ipa(repo)
        except Exception as e:  # keep old entry, do not block the other app
            print(f"WARN {repo}: {e}; keeping {app['name']} {app.get('version')}",
                  file=sys.stderr)
            failures += 1
            continue
        version = r["tag_name"].lstrip("v")
        entry = {"version": version, "date": r["published_at"],
                 "downloadURL": ipa["browser_download_url"],
                 "size": ipa["size"], "minOSVersion": min_os}
        app.update({"version": version, "versionDate": r["published_at"],
                    "downloadURL": ipa["browser_download_url"],
                    "size": ipa["size"]})
        app["versions"] = [entry] + [v for v in app.get("versions", [])
                                     if v["version"] != version]
        print(f"stable {app['name']} {version}")
    (root / "source.json").write_text(
        json.dumps(src, indent=2, ensure_ascii=False) + "\n")
    return 1 if failures == len(UPSTREAMS) else 0


if __name__ == "__main__":
    sys.exit(main())
