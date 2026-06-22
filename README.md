# AstroSummary

AstroSummary is a small Python command-line tool for summarizing astrophotography light frames.

It scans a project root, looks under `Data/**/LIGHT`, groups matching FITS files by filter and date, and prints a table with file counts and total exposure time in minutes. It also includes per-filter totals and a grand total row.

## Install

From the project root:

```bash
python -m pip install -e .
```

## Run

After installation, run:

```bash
astrosummary
```

You can also point it at a specific project directory:

```bash
astrosummary "C:/Users/ken/Development/astrosummary"
```