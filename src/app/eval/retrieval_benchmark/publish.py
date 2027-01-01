"""Commit results/ and push it to its own branch. Never touches main.

    GITHUB_TOKEN=... python -m app.eval.retrieval_benchmark.publish

The token is read from the environment by git itself: it is not written to disk, the URL or the log.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

CREDENTIALS = '!f() { echo username=x-access-token; echo "password=$GITHUB_TOKEN"; }; f'


def publish(repo: Path) -> None:
    def git(*args: str, **kw) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], check=True, text=True, stdout=subprocess.PIPE, **kw).stdout.strip()

    branch = git("branch", "--show-current")
    if not branch.startswith("benchmark-results-"):
        branch = f"benchmark-results-{time.strftime('%Y%m%d-%H%M%S')}"
        git("switch", "-q", "-c", branch)
    git("add", "results")
    if git("status", "--porcelain", "--", "results"):
        names = git("diff", "--cached", "--name-only", "--", "results").splitlines()
        runs = sorted({n.split("/")[2] for n in names})
        git("-c", "user.name=florvela", "-c", "user.email=florvela@users.noreply.github.com",
            "commit", "-q", "-m", f"Retrieval benchmark results: {', '.join(runs)}", "--", "results")
    if not os.environ.get("GITHUB_TOKEN"):
        print("Results committed locally, not pushed: GITHUB_TOKEN is missing.")
        return
    slug = re.search(r"github\.com[:/](.+?)(?:\.git)?$", git("remote", "get-url", "origin"))[1]
    try:
        git("-c", "credential.helper=", "-c", f"credential.helper={CREDENTIALS}", "push", "-q", f"https://github.com/{slug}.git", f"HEAD:refs/heads/{branch}")
        print(f"Results pushed: https://github.com/{slug}/tree/{branch}/results/retrieval_benchmark")
    except subprocess.CalledProcessError:
        print("Results committed locally, but the push failed. Check that the token can write to the repository.")


if __name__ == "__main__":
    sys.exit(publish(Path(__file__).resolve().parents[4]))
