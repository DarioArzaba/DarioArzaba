"""Space Shooter leaderboard for the profile README.

Players finish a game and open an issue titled "score: <number>".
The workflow runs:   python3 scripts/scores.py "<issue title>" "<github login>"
which keeps each player's best score in data/scores.json and rewrites the
leaderboard between the LEADERBOARD markers in README.md.
The last line printed is the reply posted on the issue.
"""
import datetime
import json
import re
import sys

DATA = "data/scores.json"
README = "README.md"
START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
MAX_SCORE = 99999   # anything above this is almost certainly not a real game
TOP = 10


def load():
    try:
        with open(DATA) as fh:
            return json.load(fh)
    except FileNotFoundError:
        return []


def table(scores):
    if not scores:
        return "_No scores yet. Be the first!_"
    rows = ["| # | Player | Score | Date |", "|:-:|:--|--:|:-:|"]
    for i, s in enumerate(scores[:TOP], 1):
        rows.append(f"| {i} | [@{s['player']}](https://github.com/{s['player']}) | {s['score']} | {s['date']} |")
    return "\n".join(rows)


def write_readme(scores):
    with open(README) as fh:
        text = fh.read()
    a, b = text.index(START) + len(START), text.index(END)
    text = text[:a] + "\n" + table(scores) + "\n" + text[b:]
    with open(README, "w") as fh:
        fh.write(text)


def main():
    title = sys.argv[1] if len(sys.argv) > 1 else ""
    player = re.sub(r"[^A-Za-z0-9-]", "", sys.argv[2] if len(sys.argv) > 2 else "")[:39]
    scores = load()
    m = re.match(r"^\s*score:\s*(\d{1,6})\s*$", title, re.I)
    if not m or not player:
        print("That doesn't look like a score from the game, so I left the leaderboard as it was.")
        return
    score = int(m.group(1))
    if score > MAX_SCORE:
        print("That score is a little too good to be true, so I didn't add it 🙂")
        return
    today = datetime.date.today().isoformat()
    mine = next((s for s in scores if s["player"].lower() == player.lower()), None)
    if mine and mine["score"] >= score:
        print(f"Thanks for playing, @{player}! Your best is still {mine['score']}, so the leaderboard stays the same.")
        write_readme(scores)
        return
    if mine:
        mine.update(score=score, date=today)
    else:
        scores.append({"player": player, "score": score, "date": today})
    scores.sort(key=lambda s: (-s["score"], s["date"]))
    with open(DATA, "w") as fh:
        json.dump(scores, fh, indent=2)
        fh.write("\n")
    write_readme(scores)
    rank = next(i for i, s in enumerate(scores, 1) if s["player"] == player)
    where = f"#{rank} on the leaderboard" if rank <= TOP else f"#{rank} overall (top {TOP} are shown)"
    print(f"🚀 Score saved, @{player}: {score} points, {where}. Thanks for playing!")


if __name__ == "__main__":
    main()
