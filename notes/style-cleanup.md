Style cleanup pass on a Quarto revealjs deck in /Users/lshsa2/code/seabbs/MunsterHowILLM for Sam Abbott (talk tomorrow, 7 Dec 2026, to senior epidemiologists and modellers at Münster, many new to agents).

Sam's steer: "Note language style in the first deck, apply everywhere. Watch for agent blah blah. See commits on that HPRU talk for all the work we did to clean up."

The first deck is talk 1, `_partials/hpru/*.qmd` in this repo, which Sam pruned over ~97 commits. Its history is in /Users/lshsa2/code/seabbs/HPRUNetworkAgentsandIDM. Before editing, read:
1. The final HPRU partials (`_partials/hpru/*.qmd`): this is the target voice. Plain, short, concrete bullets; formal titles that say what the slide is ("How we use agents to develop EpiNow2", "Estimating the size of..."); boxes headed "What it is / The problem / How agents help"; no jargon without a gloss; no clever titles.
2. `git -C /Users/lshsa2/code/seabbs/HPRUNetworkAgentsandIDM log -p --reverse -- _partials slides.qmd` — skim the `fix:` commits and "plainer language from reviewer feedback" to see what Sam cut and how he reworded. Also `notes/llmisms.md`, `notes/style.md`, `notes/drafting-rules.md` in this repo.

Then edit YOUR files only (listed below) so they read like talk 1:
- Cut agent blah: bolted-on clauses after commas, morals at the end of slides, point-stamps, slogans, colon glosses, rule-of-three lists, negative parallelisms ("not X, but Y"), title echoes, promise tails, cute or punny titles, needless precision and internal detail an outside audience does not need (commit hashes in prose, internal tool names without a gloss, file paths), stacked numbers.
- Plain words for an entry-level audience. Say what a thing is in a few words the first time.
- Fewer words. Bullets of one line where possible. Prefer cutting a bullet to squeezing it.
- Titles in talk 1's formal style.
- UK English. No: comprehensive, leverage, robust, novel, landscape, framework (vague), seamless, harness (verb), streamline, pivotal, nuanced, foster, facilitate, utilize.
- Keep every factual claim you keep accurate. Do not add new claims or numbers. Keep `<!-- CHECK -->` comments. Keep figures and attributions (attribution lines are sources only; trim commentary out of them).
- Lines under ~80 characters in source, no trailing whitespace. Run `./scripts/lint.sh` when done.

Do not commit and do not run quarto render (other agents are editing other files; the lead commits and renders). Report back: per file, the main changes (titles before → after) and anything you cut that Sam may want back.
