"""StatsBomb open data, read from one fixed version so that every number can be made again."""

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

COMMIT = "4b73468fc5b0f1950f9f66fada70ad3a4f9327cb"
URL = f"https://raw.githubusercontent.com/statsbomb/open-data/{COMMIT}/data/"
CACHE = Path(__file__).parents[2] / "data" / "raw"
TOURNAMENTS = {
    "World Cup 2023": (72, 107),
    "Euro 2022": (53, 106),
    "Euro 2025": (53, 315),
}


def read(path: str):
    """One JSON file, from the copy on disk if there is one."""
    copy = CACHE / path
    if not copy.exists():
        for attempt in range(4):
            try:
                with urllib.request.urlopen(URL + path, timeout=30) as reply:
                    body = reply.read()
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
        copy.parent.mkdir(parents=True, exist_ok=True)
        part = copy.with_suffix(f".{id(body)}.part")  # a stopped download must not leave half a file
        part.write_bytes(body)
        part.replace(copy)
    return json.loads(copy.read_bytes())


def matches() -> list[dict]:
    found = []
    for tournament, (competition, season) in TOURNAMENTS.items():
        for match in read(f"matches/{competition}/{season}.json"):
            found.append(
                {
                    "id": match["match_id"],
                    "tournament": tournament,
                    "date": match["match_date"],
                    "stage": match["competition_stage"]["name"],
                    "home": team_name(match["home_team"]["home_team_name"]),
                    "away": team_name(match["away_team"]["away_team_name"]),
                    "score": [match["home_score"], match["away_score"]],
                }
            )
    return sorted(found, key=lambda match: (match["date"], match["id"]))


def team_name(name: str) -> str:
    """The files write one team as "Spain Women's" and another as "WNT Finland" or "Wales W"."""
    name = name.removesuffix(" Women's").removeprefix("WNT ").removesuffix(" WNT").removesuffix(" W")
    return name.strip()


def each_match(work, workers: int = 12) -> list:
    """work(match) for every match, in date order."""
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(work, matches()))
