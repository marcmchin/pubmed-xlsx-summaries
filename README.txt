PubMed One-Sentence Summary Generator
====================================

This script reads PubMed links from an Excel file, fetches abstracts,
estimates OpenAI API cost, and writes one-sentence academic summaries
back into the Excel file without altering formatting.

--------------------------------------------------
REQUIREMENTS
--------------------------------------------------

1. Python 3.9 or newer
   Download: https://www.python.org/downloads/

2. Internet access

3. An OpenAI API key
   Get one at: https://platform.openai.com/account/api-keys

--------------------------------------------------
FILES IN THIS FOLDER
--------------------------------------------------

- summarize_pubmed.py     (main script)
- README.txt              (this file)
- requirements.txt        (pip dependencies)
- example.env             (template for API key)
- setup.bat               (Windows setup)
- setup.sh                (macOS/Linux setup)

--------------------------------------------------
SETUP (FIRST TIME ONLY)
--------------------------------------------------

1. Place your Excel file (.xlsx) in this folder

2. Rename `example.env` to `.env` and paste your OpenAI API key:
   OPENAI_API_KEY=sk-your-api-key-here

3. Run the setup script:

   Windows:
     double-click setup.bat or run in terminal:
     setup.bat

   macOS / Linux:
     bash setup.sh
     (or chmod +x setup.sh and ./setup.sh)

   This will:
   - Create a Python virtual environment (.venv)
   - Activate it
   - Install all required dependencies

--------------------------------------------------
USING THE SCRIPT
--------------------------------------------------

1. Activate the virtual environment:

   Windows:
     .venv\Scripts\activate

   macOS / Linux:
     source .venv/bin/activate

2. Run the script:

   python summarize_pubmed.py

3. Follow the prompts:
   - Select Excel file (if multiple)
   - Select sheets to process
   - Select PubMed column
   - Select summary output column

4. The script will:
   - Fetch PubMed abstracts
   - Estimate token usage and cost
   - Ask for confirmation before spending money
   - Generate one-sentence summaries
   - Write results into the Excel file

--------------------------------------------------
IMPORTANT NOTES
--------------------------------------------------

• PubMed column must contain valid PubMed URLs
• Summary column must exist (can be empty)
• Existing Excel formatting is preserved
• Rows with existing summaries are skipped
• Abstracts are reused to avoid double fetching
• Rate-limited to comply with PubMed usage rules

--------------------------------------------------
TROUBLESHOOTING
--------------------------------------------------

If the script stops unexpectedly:
- Re-run it (completed rows are skipped)
- Check your internet connection
- Ensure the API key in .env is valid
- Make sure the Excel file is closed while running

--------------------------------------------------
COST WARNING
--------------------------------------------------

Running this script WILL consume OpenAI API credits.
Always review the cost estimate before proceeding.
