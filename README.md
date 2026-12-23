# Goodfield — Proof of progress

An open-source, mobile-first reading room for [POIDH bounty #1627](https://www.gnars.com/community/bounties/8453/1627). The public edition groups positive reporting by impact lens, links every headline to its publisher, and gives each story a shareable source receipt. Original abstract artwork is generated deterministically and is explicitly labeled as illustration.

## Run locally

Python 3.10+ is sufficient. Run `python3 scripts/build.py --refresh`, then `python3 -m http.server 8000` and open http://localhost:8000. Run `python3 -m unittest discover -s tests -v` for checks. The committed edition works offline.

## Refresh and trust

The GitHub Pages workflow rebuilds and deploys every six hours from three public RSS feeds: Reasons to be Cheerful, Good News Network and The Optimist Daily. It validates source hosts and HTTPS, removes duplicate URLs, filters by headline keywords and excludes selected distress and bait terms. This is a heuristic, not a fact-check. Each source remains responsible for its reporting. Feed failures preserve the previous edition for that source. No account, API key, tracking or paid service is required.

Enable GitHub Pages with GitHub Actions as its source to publish. Scheduled workflows can be delayed by GitHub. Headlines and linked articles belong to their publishers. Original code and artwork are MIT licensed.

## Live edition and evidence

- [Live Goodfield](https://akashjadon04.github.io/goodfield-1627/)
- [Desktop capture of the deployed site](proof/live-desktop.png)
- [Mobile layout capture](proof/local-mobile.png)

The desktop capture was taken from the public deployment. Search, topic filters, saved stories and source receipts were checked in Chromium. The mobile capture was taken from the same build locally.
