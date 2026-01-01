
# PubMed One-Sentence Summary Generator

This script reads PubMed links from an Excel file, fetches abstracts, estimates OpenAI API cost, and writes one-sentence academic summaries back into the Excel file **without altering formatting**. It supports multiple sheets, batch processing, and reuses fetched abstracts to minimize PubMed requests.

---

## DISCLAIMER
The script and README files were created using GPT-5, not myself. The script is intended for personal use to boost productivity.

---

## Features

- Fetches abstracts from PubMed automatically
- Generates one-sentence findings-focused summaries using OpenAI GPT
- Estimates token usage and cost before proceeding
- Preserves existing Excel formatting
- Skips rows that already have a summary
- Supports multiple sheets and configurable columns
- Batch processing with markers for each abstract
- Virtual environment compatible (`.venv`)

---

## Requirements

- Python 3.9 or newer
- Internet connection
- OpenAI API key ([get it here](https://platform.openai.com/account/api-keys))

---

## Files

```

summarize_pubmed.py   - main script
README.md             - this file
requirements.txt      - Python dependencies
example.env           - template for your OpenAI API key
setup.bat             - Windows virtual environment setup
setup.sh              - macOS/Linux virtual environment setup

````

---

## Setup

1. Place your Excel file (`.xlsx`) in this folder.
2. Rename `example.env` to `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-api-key-here
````

3. Run the setup script to create and configure the virtual environment:

* **Windows**: double-click `setup.bat` or run in terminal:

```bat
setup.bat
```

* **macOS / Linux**:

```bash
bash setup.sh
```

This will:

* Create a Python virtual environment (`.venv`)
* Install all required dependencies

---

## Usage

1. Activate the virtual environment:

* **Windows**:

```bat
.venv\Scripts\activate
```

* **macOS / Linux**:

```bash
source .venv/bin/activate
```

2. Run the script:

```bash
python summarize_pubmed.py
```

3. Follow the interactive prompts:

* Select the Excel file (if multiple files exist)
* Select sheets to process
* Specify PubMed column
* Specify summary column

4. The script will:

* Fetch abstracts from PubMed
* Estimate token usage and cost
* Prompt for confirmation before spending API credits
* Generate one-sentence summaries for each abstract
* Write results into the Excel file

---

## Important Notes

* PubMed column must contain valid PubMed URLs
* Summary column must exist (can be empty)
* Existing Excel formatting is preserved
* Rows with existing summaries are skipped
* Abstracts are reused to avoid double fetching
* The script is rate-limited to comply with PubMed rules
* Running the script consumes OpenAI API credits — review cost before proceeding

---

## Troubleshooting

* If the script stops unexpectedly, re-run it. Completed rows are skipped.
* Make sure the Excel file is **closed** while running.
* Check your internet connection.
* Verify your `.env` file contains a valid API key.

---

## Cost Estimation

The script calculates:

* Approximate input tokens
* Approximate output tokens
* Estimated cost in USD

You must confirm to proceed, preventing accidental API usage.

---

## Contact

For questions or support, contact the repository owner.

