# Rules for coding assistants

These apply to every assistant working on this repository (Codex reads `AGENTS.md`; Claude Code reads it through `CLAUDE.md`). The owner's own instructions in a conversation come first.

## Before you start

- Run `git pull`. More than one assistant works here.
- Read `README.md`, then the parts of `docs/CONTRACT.md` for the files you will touch.

## `main` is the live game

Every push to `main` updates the game on the owner's phone once the tests pass.

- Work on a new branch and open a pull request. That runs all the tests and publishes nothing.
- Don't push to `main` or merge unless the owner asked for that change to go live. A request to fix or build something is not that by itself: say it is ready for review.
- Never rewrite the history of `main`.

## Changes

- Do what was asked and nothing else. Car tuning, tracks, pedal feel and the look of the game change only on request.
- Keep it working offline: no requests to other sites while playing, no packages or build step the game needs to run.
- Keep saved best laps and settings working (`garage-gp`, `garage-gp-best`, `garage-gp-menu` and the ghosts in `garage-gp-ghost/…` in the browser's storage).
- Keep it light enough for 60 frames a second on an iPhone. The PC version (`js/pc/`) may be heavier, but nothing of it may reach the phone.
- If a change alters behaviour on purpose, update its test and say so. Never delete or loosen a test to make it pass.

## Tests

    npm test                                  # driving, no browser needed
    node test/screens/controls.cjs            # touch, keyboard, layouts
    node test/screens/trial.cjs               # time trial records, medals and the ghost
    node test/screens/cup.cjs                 # a whole cup: three races, the points table, closing the game halfway
    node test/screens/drive.cjs               # real touches on both tracks: throttle, brake, racing line, gaps, pause
    node test/screens/pc.cjs                  # PC version: Ultra graphics, a pretend sim wheel, and phones left alone
    node test/screens/offline.cjs             # offline start and updates
    node test/screens/offline.cjs --real      # the same with the real game

The `test/screens` ones need Playwright with Chromium. Report what you ran, what failed and what you could not check. None of them can show how the game feels or runs on a real iPhone.

## Privacy

This repository is public.

- Commit with a no-reply address (`git config user.email` before the first commit). Never put the owner's email or name in a commit, file or message.
- No passwords, keys or private links, and nothing copied from the owner's private repositories.

## When you finish

Leave a short note in the pull request, or in your reply: what changed and why, tests run with their results, known risks, and the next step.
