import json
from pathlib import Path
from copy import deepcopy
import pandas as pd
import sys

HERE = Path(__file__).parent
MIN_PLAY_TIME = 10000 # ms
DELETE_KEYS = ["ts", "platform", "conn_country", "ip_addr", "reason_start", "reason_end", "shuffle", "skipped", "offline", "offline_timestamp", "incognito_mode", "ms_played"]

def add_play_to_history(play, play_type, track_history):
    if play["spotify_track_uri"] in track_history:
        track_history[play["spotify_track_uri"]][play_type + "s"] += 1
        track_history[play["spotify_track_uri"]]["played_seconds"] += play["ms_played"] / 1000
    else:
        play_copy = deepcopy(play)
        play_copy["plays"] = 0
        play_copy["skips"] = 0
        play_copy["others"] = 0
        play_copy[play_type + "s"] += 1
        play_copy["played_seconds"] = play_copy["ms_played"] / 1000
        for key in [key for key in play_copy]:
            if play_copy[key] == None or key in DELETE_KEYS:
                del play_copy[key]
        track_history[play["spotify_track_uri"]] = play_copy

def main():
    history = []
    data_path = Path(sys.argv[1])
    for history_file in data_path.glob("**/*.json"):
        with history_file.open("r") as fd:
            history += json.load(fd)

    track_history = dict()
    for play in history:
        if play["spotify_track_uri"]: # is a track (not podcast etc)
            if not (play["ms_played"] < MIN_PLAY_TIME):
                add_play_to_history(play, "play", track_history)
            elif play["skipped"] == True:
                add_play_to_history(play, "skip", track_history)
            else:
                add_play_to_history(play, "other", track_history)

    track_list = sorted([track_history[track] for track in track_history], key= lambda x: x["plays"], reverse=True) # convert to list
    df = pd.DataFrame(track_list)
    df.to_excel("output_file.xlsx", index=False)

if __name__ == "__main__":
    main()