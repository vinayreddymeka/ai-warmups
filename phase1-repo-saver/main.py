"""repo-saver: save a GitHub user's repos and list them later."""

import argparse
import sys

from db import connect, list_repos, save_repos
from github_client import UserNotFoundError, get_repos


def build_parser() -> argparse.ArgumentParser:
    """Describe the commands a user can type."""

    parser = argparse.ArgumentParser(prog="repo-saver")
    commands = parser.add_subparsers(dest="command", required=True)

    fetch = commands.add_parser("fetch")
    fetch.add_argument("user")

    show = commands.add_parser("list")
    show.add_argument("--language")

    return parser


def run_fetch(user: str) -> None:
    """Get a user's repos from GitHub and save them."""

    repos = get_repos(user)
    con = connect()
    save_repos(con, repos)
    con.close()
    print(f"Saved {len(repos)} repos for user {user}.")


def run_list(language: str | None) -> None:
    """Print the saved repos, one per line."""

    con = connect()
    for row in list_repos(con, language):
        print(f"{row['name']:<30} {row['language'] or '-':<10} {row['stars']:>5}")
    con.close()

def main() -> None:
    args = build_parser().parse_args()
    if args.command == "fetch":
        try:
            run_fetch(args.user)
        except UserNotFoundError as e:
            sys.exit(str(e))
    else:
        run_list(args.language)


if __name__ == "__main__":
    main()
