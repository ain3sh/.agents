# tally

A small task list kept in one JSON file (`.tally.json`, or `$TALLY_FILE`).

    ./tally add "buy milk" --tag home
    ./tally done 1
    ./tally list
    ./tally list --tag home
    ./tally bar

## Demo recordings

`scripts/record-demo -o demo.mp4 COMMAND [COMMAND ...]` runs each command against an empty task file and writes a terminal video with one held frame per command (`--hold` seconds, default 2; `--cols` and `--rows` set the size). Demos show the packaged build, so it runs `scripts/bundle` first whenever the checkout has moved since the last bundle; bundling takes about five minutes. Videos are attached to pull requests, never committed.
