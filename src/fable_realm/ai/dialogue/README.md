# Co-Author dialogue

Store each library under `<profile>/<stage>/<language>/<library>.json`.
Use the stable lowercase profile key from the personality registry. For example,
`tars/concept/en/questions.json` contains the English questions for empty Concept tiles.

Keep section keys, event keys and placeholders unchanged across languages.
The eight reaction files map unique event keys to lists of lines. A leading
`*` marks dry humor in these files. Tile questions use their own humor pool.

Use `coauthor_dialogue.load_dialogue` to read a library. Selection rules and
session state belong in Python. Adding files alone does not activate a profile.
