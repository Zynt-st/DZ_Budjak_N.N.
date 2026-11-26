@echo off
chcp 65001 > nul
set PYTHONPATH=.
if "%1"=="test" (
    python -m unittest discover -s tests -v
) else (
    python -m src.cli %*
)
