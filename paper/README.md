# Editing the research note

The static site lives in `docs/index.html`. The source is [article.html](article.html). Edit that template rather than hand-editing the generated page. Its HTML and CSS are local, so the finished page opens directly from disk and makes no external requests on load.

From the repository root run

```bash
python tools/verify.py
python tools/render_paper.py
python tools/render_paper.py --check
python -m http.server 8000 --directory docs --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:8000/). Commit the template and the regenerated HTML together. The generator uses Python 3.10+ and no third-party modules. It substitutes double-brace fields for measured charts and tables. Write an evidence ID in square brackets, for example `[E10]`, to link to its archived data. File mappings and snapshot revision live in [render_paper.py](../tools/render_paper.py).

When adding results, preserve existing evidence IDs. Record a new evidence snapshot before changing REV. Review the abstract, denominators, intervals, negative controls and hard-coded narrative claims manually. The generator validates key counts and totals but cannot fact-check every sentence. Run the verifier again after editing. Keep unfinished runs and hypotheses separate from completed results.

## Deployment

The site is prepared for GitHub Pages from the main branch's /docs folder. There is no automated publishing workflow. The empty .nojekyll file allows direct static serving. Do not assume a private repository means a private site. Review the [Pages visibility guidance](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) and every file in docs before enabling it. Absolute evidence links require repository access while the project is private.
