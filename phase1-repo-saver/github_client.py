"""Python fluency task 6: a small GitHub client with a hand-written retry decorator."""

import functools
import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()  # searches upward from this file, so a .env at the repo root is found

API_URL = "https://api.github.com"


class UserNotFoundError(Exception):
    """Raised when GitHub answers 404 for a username."""


def _is_retryable(exc: Exception) -> bool:
    """Retry timeouts and 5xx responses; everything else fails immediately."""
    if isinstance(exc, httpx.TimeoutException):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.is_server_error  # 500-599
    return False


def retry(times: int = 3, base_delay: float = 1):
    """Retry the wrapped function up to `times` more times on timeouts and 5xx.

    Waits base_delay * 2**n between attempts: 1, 2, then 4 seconds for times=3.
    After the last retry fails, the original exception is re-raised.
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    if not _is_retryable(exc) or attempt == times:
                        raise
                    time.sleep(base_delay * 2**attempt)

        return wrapper

    return decorator


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


@retry(times=3)
def get_repos(user: str) -> list[dict]:
    """Return the public repos of `user` as {name, stars, language, updated_at} dicts."""
    with httpx.Client(timeout=5) as client:
        response = client.get(
            f"{API_URL}/users/{user}/repos",
            headers=_headers(),
            params={"per_page": 100},
        )
        if response.status_code == 404:
            raise UserNotFoundError(f"GitHub user {user!r} does not exist.")
        response.raise_for_status()
        return [
            {
                "name": repo["name"],
                "stars": repo["stargazers_count"],
                "language": repo["language"],
                "updated_at": repo["updated_at"],
            }
            for repo in response.json()
        ]


if __name__ == "__main__":
    import sys

    username = sys.argv[1] if len(sys.argv) > 1 else "octocat"
    try:
        for repo in get_repos(username):
            print(f"{repo['name']:<30} ★{repo['stars']:<6} {repo['language'] or '-':<12} {repo['updated_at']}")
    except UserNotFoundError as e:
        sys.exit(str(e))