---
name: new-feature
description: Use when adding a new feature folder or module to this project. Not for adding a goal, which only needs an entry in goals.json.
---

# New Feature

1. Look at one existing feature folder and follow its file layout and naming.
2. Create the folder at `src/features/` plus the feature name, with its code and tests.
3. If the feature has a rule or gotcha an agent would miss, write it down in about 20 to 50 lines. If all its code is in one folder, use `CLAUDE.md` in that folder. If its code is spread across folders, use a file named after the feature in the .claude/rules folder, with `paths:` listing each folder.
4. Add one line for the feature to the feature map in the root `CLAUDE.md`.
5. If you made a significant design choice, record it in the docs/decisions folder and link to it from the feature file.
6. Run the feature's tests, then the project's full test suite.
