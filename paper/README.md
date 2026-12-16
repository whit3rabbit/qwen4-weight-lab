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

GitHub Pages serves the `docs` branch, which holds only `index.html`, `strength.svg`, `.nojekyll` and a short README. Do not edit that branch by hand. Commit the template and the regenerated `docs/index.html` to main. The [Pages workflow](../.github/workflows/pages.yml) runs the verifier and `render_paper.py --check`, then copies those files to the branch. To publish by hand, run `tools/publish_docs_branch.sh --push` from the repository root.

To enable the site, open Settings → Pages, choose Deploy from a branch, and select `docs` with `/ (root)`. It appears at https://whit3rabbit.github.io/qwen4-weight-lab/. The repository and site are public. Review every file in docs before publishing. See GitHub's [publishing source guidance](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
