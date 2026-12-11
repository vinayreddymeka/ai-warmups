"""Tests for db.py. Run them with: uv run pytest"""

from db import connect, list_repos, save_repos


def test_list_filters_by_language_and_sorts_by_stars(tmp_path):

    con = connect(str(tmp_path / "test.db"))
    save_repos(con, [
        {"name": "small", "language": "Python", "stars": 5},
        {"name": "medium", "language": "Java", "stars": 9},
        {"name": "big", "language": "Python", "stars": 50},
    ])
    rows = list_repos(con, "Python")
    con.close()
    assert [row["name"] for row in rows] == ["big", "small"]


def test_saving_the_same_repo_twice_replaces_it(tmp_path):
    con = connect(str(tmp_path / "test.db"))
    save_repos(con, [{"name": "demo", "language": "Python", "stars": 5}])
    save_repos(con, [{"name": "demo", "language": "Python", "stars": 10}])
    rows = list_repos(con)
    con.close()
    assert len(rows) == 1
    assert rows[0]["stars"] == 10
    
