"""Save repos to a SQLite database and read them back."""

import sqlite3


def connect(path: str = "repos.db") -> sqlite3.Connection:
    """Open the database file and make sure the repos table exists."""

    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS repos (name TEXT PRIMARY KEY, language TEXT, stars INTEGER)")
    return con


def save_repos(con: sqlite3.Connection, repos: list[dict]) -> None:
    """Save the repos, replacing any that are already saved."""

    rows = [(repo["name"], repo["language"], repo["stars"]) for repo in repos]
    with con:
        con.executemany("INSERT OR REPLACE INTO repos VALUES (?, ?, ?)", rows)


def list_repos(con: sqlite3.Connection, language: str | None = None) -> list[sqlite3.Row]:
    """Return the saved repos, most stars first. Pass a language to get only those."""

    if language:
        return con.execute("SELECT * FROM repos WHERE language = ? ORDER BY stars DESC", (language,)).fetchall()
    return con.execute("SELECT * FROM repos ORDER BY stars DESC").fetchall()

if __name__ == "__main__":  # a quick check: runs only with `uv run python db.py`
    con = connect(":memory:")  # ":memory:" = a throwaway database, no file
    save_repos(con, [
        {"name": "small", "language": "Python", "stars": 5},
        {"name": "medium", "language": "Java", "stars": 9},
        {"name": "big", "language": "Python", "stars": 50},
    ])
    print("all:   ", [row["name"] for row in list_repos(con)])
    print("python:", [row["name"] for row in list_repos(con, "Python")])
    con.close()
