# Milestone 3: PDF Text Cleaning

This milestone adds a text-cleaning layer after PDF extraction.

## What it does

- Normalizes line endings and common whitespace characters
- Removes lines containing only page numbers
- Collapses excessive blank lines
- Joins lines that appear to be broken mid-sentence
- Rejoins words split by a hyphen at a line break
- Preserves paragraph breaks and likely headings/list items
- Returns raw and cleaned text so the results can be compared

## Test

Run the app:

```powershell
python -m uvicorn app.main:app --reload
```

Open:

http://127.0.0.1:8000/docs

Use **POST /documents/upload** to upload a PDF. The response now includes:

- `raw_text`
- `cleaned_text`
- `raw_character_count`
- `cleaned_character_count`

## Limitations

PDF layouts vary widely. This is a general-purpose heuristic cleaner, not a perfect layout reconstruction engine. Tables, columns, headers/footers, and scanned PDFs may still need specialized handling in later milestones.
