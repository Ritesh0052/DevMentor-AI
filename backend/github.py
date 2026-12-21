"""Read bounded public GitHub content only. No redirects or arbitrary destinations."""

import base64
import json
import re
from pathlib import PurePosixPath
from urllib.parse import quote

import httpx


def repo_name(url):
    m = re.fullmatch(
        r"https://github\.com/([A-Za-z0-9][A-Za-z0-9-]{0,38}/[a-zA-Z0-9_-][a-zA-Z0-9_.-]{0,99})/?",
        url,
    )
    if not m:
        raise ValueError("Use https://github.com/owner/repository")
    return m[1].removesuffix(".git")


async def fetch(api, path, params=None):
    async with api.stream("GET", path, params=params) as r:
        r.raise_for_status()
        data = bytearray()
        async for part in r.aiter_bytes():
            data.extend(part)
            if len(data) > 2500000:
                raise ValueError("Repository too large.")
        return json.loads(data)


async def inspect_repo(url: str, path: str = "", commit: str = ""):
    name = repo_name(url)
    root = "https://api.github.com/repos/" + name
    async with httpx.AsyncClient(
        trust_env=False, timeout=8, follow_redirects=False
    ) as api:
        if path:
            if (
                not re.fullmatch("[a-f0-9]{40}", commit)
                or any(part in ("", ".", "..") for part in path.split("/"))
                or "\\" in path
            ):
                raise ValueError("Invalid file reference.")
            if PurePosixPath(path).name.lower() not in {
                "readme",
                "license",
                "dockerfile",
                "makefile",
                "gemfile",
            } and PurePosixPath(path).suffix.lower() not in [
                ".md",
                ".rst",
                ".txt",
                ".json",
                ".toml",
                ".mod",
                ".js",
                ".ts",
                ".tsx",
                ".jsx",
                ".py",
                ".java",
                ".go",
                ".rs",
                ".c",
                ".h",
                ".cpp",
                ".cs",
                ".rb",
                ".yaml",
                ".yml",
                ".html",
                ".css",
                ".sql",
                ".xml",
                ".kt",
                ".sh",
            ]:
                raise ValueError("Unsupported source type.")
            obj = await fetch(api, root + "/contents/" + quote(path), {"ref": commit})
            if (
                obj.get("type") != "file"
                or obj.get("size", 0) > 64000
                or obj.get("encoding") != "base64"
            ):
                raise ValueError("Choose a regular text file below 64 KB.")
            text = base64.b64decode(obj["content"]).decode()
            if "\0" in text:
                raise ValueError("Binary file.")
            return {"path": path, "commit": commit, "text": text}
        info = await fetch(api, root)
        if info.get("private"):
            raise ValueError("Public repositories only.")
        sha = (
            await fetch(
                api, root + "/commits/" + quote(info["default_branch"], safe="")
            )
        )["sha"]
        if not re.fullmatch("[a-f0-9]{40}", sha):
            raise ValueError("Invalid revision.")
        tree = await fetch(api, root + "/git/trees/" + sha, {"recursive": "1"})
        sizes = {
            f["path"]: f.get("size", 0)
            for f in tree["tree"]
            if f["type"] == "blob"
            and f["mode"] in ("100644", "100755")
            and f.get("size", 0) <= 64000
        }
        files = list(sizes)
        return {
            "repo": name,
            "description": info["description"],
            "language": info["language"],
            "branch": info["default_branch"],
            "commit": sha,
            "files": files[:500],
            "sizes": [sizes[path] for path in files[:500]],
            "truncated": tree["truncated"] or len(files) > 500,
        }


async def repository(url, path="", commit=""):
    try:
        return await inspect_repo(url, path, commit)
    except httpx.HTTPStatusError as e:
        return {
            "error": f"GitHub HTTP {e.response.status_code}. Check public access, rate limit, branch and files."
        }
    except (httpx.HTTPError, KeyError, TypeError, AttributeError):
        return {"error": "GitHub unavailable or unsupported repository."}
    except ValueError:
        return {
            "error": "Invalid URL, oversized tree or unsupported file. Choose a public repository and small UTF-8 source file."
        }
