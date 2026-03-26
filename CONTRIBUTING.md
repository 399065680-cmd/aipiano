# Contributing

Thanks for contributing to `aipiano`.

## Development Setup

1. Install Python 3.10+ and FFmpeg.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Start the app:
   - `uvicorn app.main:app --reload`

## Contribution Workflow

1. Create a feature branch from `main`.
2. Keep changes focused and small when possible.
3. Run basic checks before opening a PR:
   - `python -m compileall app`
4. Open a Pull Request with:
   - clear summary
   - test plan
   - screenshots for UI changes

## Code Style

- Prefer clear, simple Python and JavaScript.
- Keep public API responses backward compatible when possible.
- Avoid committing generated artifacts and local environment files.

