# Milestone 9 — Batch 7: GitHub Actions CI

This update adds automated continuous integration for DocuMind.

## What it does

- Runs the backend pytest suite on pushes and pull requests targeting `main`.
- Installs the exact frontend dependency tree from `frontend/package-lock.json` and runs the production build.
- Uses separate jobs so backend and frontend checks run independently.
- Uses read-only repository permissions and cancels superseded runs on the same ref.

## Apply

Extract the ZIP into the repository root. The workflow must be located at:

`.github/workflows/ci.yml`

No application code, environment files, databases, or dependencies are changed.

## Verify

1. Commit and push the new workflow to `main`.
2. Open the repository on GitHub and select the **Actions** tab.
3. Open the `DocuMind CI` workflow run triggered by the push.
4. Confirm both **Backend tests** and **Frontend production build** jobs pass.

If a job fails, open it and share the failing step's output so it can be corrected before proceeding.
