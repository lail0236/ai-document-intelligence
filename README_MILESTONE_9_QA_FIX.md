# Milestone 9 — QA Relevance Fix

This patch updates only `app/services/qa_service.py`. It introduces a minimum combined relevance score of 0.20 before a sentence or list block can be included in an extractive answer. This prevents clearly unrelated retrieved passages from being presented as answers.

## Install
1. Extract this ZIP into the project root.
2. Allow the `app` folder to merge with the existing folder and replace `qa_service.py` when prompted.
3. Run `py -m pytest`.

No database changes, environment changes, API keys, or new dependencies are required.
