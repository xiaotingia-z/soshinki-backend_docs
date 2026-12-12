# soshinki-backend_docs

Source of the soshinki-backend documentation,
written in reStructuredText for [Sphinx](https://www.sphinx-doc.org/) and Read the Docs.

## Build locally

```bash
cd docs
mise trust && mise install   # Python 3.12 + .venv
mise run install             # pip install -r requirements.txt
mise run html                # => docs/_build/html/index.html
```

Without mise:

```bash
cd docs
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
make html
```

## Read the Docs

`.readthedocs.yaml` builds `docs/conf.py` with Python 3.12 and `docs/requirements.txt`.
