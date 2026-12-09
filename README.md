# WHO is AI: What works when working with AI?

A 15 minute talk on what works when working with AI agents in infectious disease modelling, for the Reusable AI for Pandemic and Epidemic Intelligence Open Agent Skills Hackathon.
Sam Abbott, London School of Hygiene & Tropical Medicine.
10 December 2026, Berlin.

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
- `slides.qmd`. The deck, with one partial per section in `_partials/`
- `notes/`. The brief and the style rules for the agents that draft the deck. Read `notes/original-brief.md` and `notes/style.md` first
- `figures/`. Figures and the QR code, which points at the talk page

The slides reuse material from the [Münster talk](https://samabbott.co.uk/MunsterHowILLM/) and the [HPRU network talk](https://samabbott.co.uk/HPRUNetworkAgentsandIDM/).
