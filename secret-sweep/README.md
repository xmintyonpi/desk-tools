# secret-sweep

Inventory the likely secret and config files on a machine — **redacted**.

The report records file paths, variable *names*, and whether a value appears
present. It never writes secret values to the report. Great for a quick
"what would leak if this laptop leaked?" audit before committing anything.

```bash
python secret_sweep.py                # sweep the home directory
python secret_sweep.py ./my-project   # sweep one project (faster)
```

Output lands in `secret-inventory.md` next to where you run it. Inspect it
locally — it is itself a map of where secrets live, so don't commit it.
