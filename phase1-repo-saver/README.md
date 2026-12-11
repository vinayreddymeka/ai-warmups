# repo-saver

A small command-line app that saves a GitHub user's public repos to a SQLite database and lists them by stars.

## Example

```console
$ uv run python main.py fetch octocat
Saved 8 repos for user octocat.

$ uv run python main.py list
Spoon-Knife                    HTML       14310
Hello-World                    -           4063
octocat.github.io              CSS         1223
...

$ uv run python main.py list --language HTML
Spoon-Knife                    HTML       14310
```

## Run it

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python and the packages for you.

```bash
git clone https://github.com/vinayreddymeka/ai-warmups.git
cd ai-warmups/phase1-repo-saver
uv run python main.py fetch octocat
uv run python main.py list
```

Optional: GitHub limits how often you can call it without logging in. To raise the limit, put `GITHUB_TOKEN=your-token` in a `.env` file in this folder.

## Run the tests

```bash
uv run pytest
```

## How it works

| File | What it does |
|---|---|
| `main.py` | Reads the command you type (`argparse`) |
| `github_client.py` | Calls the GitHub API (`httpx`), and retries on timeouts and server errors |
| `db.py` | Saves and reads repos (`sqlite3`) |
| `test_db.py` | Tests for `db.py`, each on its own temporary database (`pytest`) |

## Known limits

- It fetches at most 100 repos per user.
- Repos are stored by name, so if two users have a repo with the same name, the newer fetch replaces the older one.
- The language must match GitHub's spelling: `HTML` works, `html` doesn't.
