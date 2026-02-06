BigQuery TRIM support in mini SQL executor

Supported TRIM forms:

- `TRIM(value)` — trims whitespace from both ends.
- `TRIM(value, chars)` — trims any characters in `chars` from both ends. If `chars == ""`, no trimming is performed.
- `TRIM(BOTH|LEADING|TRAILING chars FROM value)` — trims according to mode.

Run tests:

Unix / WSL:

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

Windows Powershell:

```powershell
pip install -r requirements-dev.txt
pytest -q
```
