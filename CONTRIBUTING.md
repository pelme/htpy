# Contributing to htpy

## Setting up the development environment
htpy is a standard Python package, you can pick your own way of creating the environment. This guide shows how to set up the environment with standard venv/pip. You may also use uv if you like.

htpy contains a [direnv](https://direnv.net/) `.envrc` file that will activate the venv automatically. Create the venv and install dependencies by running:

```bash
$ direnv allow
$ python -m venv .venv
$ pip install -e . --group dev
```

Run the test suite:
```bash
$ pytest
```
