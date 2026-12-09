# WHO is AI: What works when working with AI?

Four short talks on AI agents in research, for the Institute of Epidemiology and Social Medicine and IMMIDD, University of Münster.
Sam Abbott, London School of Hygiene & Tropical Medicine.
7 December 2026, 45 minutes plus discussion.

Rendered: [samabbott.co.uk/WhoisAI](https://samabbott.co.uk/WhoisAI)

## Building

Requires [Quarto](https://quarto.org/) 1.9 and, optionally, [Task](https://taskfile.dev/) and [uv](https://docs.astral.sh/uv/) for the QR code and screenshots.

```sh
task          # render the talk page and the deck to _site/
task preview  # live-reloading preview
task qr       # regenerate the QR code
task lint     # line length and trailing whitespace
```

## Layout

- `index.qmd`. The talk page, with the abstract and resources
- `slides.qmd`. The deck, four short talks with one partial per section in `_partials/`
- `_partials/hpru/`. The first talk, from [HPRUNetworkAgentsandIDM](https://github.com/seabbs/HPRUNetworkAgentsandIDM)
- `notes/`. The brief and the style rules for the agents that draft the deck. Read `notes/original-brief.md` and `notes/style.md` first
- `figures/`. Figures and the QR code, which points at the talk page

The page and slides are drafted by coding agents and steered by the author.
