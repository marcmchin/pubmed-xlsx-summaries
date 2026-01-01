import os
import re
import time
import math
import requests
from dotenv import load_dotenv
from openai import OpenAI
from openpyxl import load_workbook
from tqdm import tqdm

# ======================
# CONFIG
# ======================

BATCH_SIZE = 10
MODEL = "gpt-4o-mini"
PUBMED_DELAY = 0.34  # ≤3 requests/sec

# ---- pricing (USD / 1K tokens) ----
INPUT_COST_PER_1K = 0.00015
OUTPUT_COST_PER_1K = 0.00060

# ---- heuristic token estimates ----
TOKENS_PER_CHAR = 0.25      # ~4 chars/token
EST_OUTPUT_TOKENS = 35      # 1 sentence

# ======================
# INIT
# ======================

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ======================
# FILE SELECTION
# ======================

def select_excel_file():
    excel_files = [
        f for f in os.listdir(".")
        if f.lower().endswith((".xlsx", ".xlsm"))
        and not f.startswith("~$")
    ]

    if not excel_files:
        raise FileNotFoundError("No Excel files found.")

    if len(excel_files) == 1:
        print(f"Using Excel file: {excel_files[0]}")
        return excel_files[0]

    print("\nMultiple Excel files found:")
    for i, f in enumerate(excel_files, 1):
        print(f"  {i}. {f}")

    while True:
        choice = input("Select file number: ").strip()
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(excel_files):
                return excel_files[idx - 1]
        print("Invalid selection.")

# ======================
# SHEET SELECTION
# ======================

def select_sheets(wb):
    sheets = wb.sheetnames

    print("\nAvailable sheets:")
    for i, s in enumerate(sheets, 1):
        print(f"  {i}. {s}")

    while True:
        choice = input(
            "\nEnter sheet numbers (e.g. 1 or 1,3 or all): "
        ).strip().lower()

        if choice == "all":
            return sheets

        try:
            return [sheets[int(i.strip()) - 1] for i in choice.split(",")]
        except Exception:
            print("Invalid selection.")

# ======================
# COLUMN SELECTION
# ======================

def column_to_index(col):
    col = col.strip().upper()
    if col.isdigit():
        return int(col) - 1

    idx = 0
    for c in col:
        if not ("A" <= c <= "Z"):
            raise ValueError
        idx = idx * 26 + (ord(c) - ord("A") + 1)
    return idx - 1


def select_columns():
    while True:
        try:
            pubmed_col = input("\nEnter PubMed column (e.g. H or 8): ")
            summary_col = input("Enter summary column (e.g. G or 7): ")

            pubmed_idx = column_to_index(pubmed_col)
            summary_idx = column_to_index(summary_col)

            if pubmed_idx == summary_idx:
                raise ValueError

            print(
                f"\nUsing columns:"
                f"\n- PubMed: {pubmed_col.upper()} (index {pubmed_idx})"
                f"\n- Summary: {summary_col.upper()} (index {summary_idx})"
            )
            return pubmed_idx, summary_idx

        except Exception:
            print("Invalid column input.")

# ======================
# PUBMED
# ======================

def extract_pmid(url):
    match = re.search(r"/(\d+)/?$", str(url))
    return match.group(1) if match else None


def fetch_abstract(pmid, retries=5):
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        f"?db=pubmed&id={pmid}&retmode=xml"
    )

    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, timeout=20)
            r.raise_for_status()
            return r.text
        except requests.exceptions.RequestException:
            time.sleep(5 * attempt)

    return None


def extract_abstract_text(xml):
    if not xml:
        return None

    matches = re.findall(
        r"<AbstractText.*?>(.*?)</AbstractText>",
        xml,
        re.DOTALL,
    )

    if not matches:
        return None

    return re.sub(r"<.*?>", "", " ".join(matches)).strip()

# ======================
# COST ESTIMATION
# ======================

def estimate_cost(abstracts):
    total_input_tokens = 0
    total_output_tokens = len(abstracts) * EST_OUTPUT_TOKENS

    for a in abstracts:
        if a:
            total_input_tokens += math.ceil(len(a) * TOKENS_PER_CHAR)

    input_cost = (total_input_tokens / 1000) * INPUT_COST_PER_1K
    output_cost = (total_output_tokens / 1000) * OUTPUT_COST_PER_1K

    return total_input_tokens, total_output_tokens, input_cost + output_cost

# ======================
# GPT SUMMARIZATION
# ======================

def summarize_batch(abstracts):
    normalized = [
        a.strip() if a and a.strip() else "[NO ABSTRACT PROVIDED]"
        for a in abstracts
    ]

    prompt = (
        "For each abstract below, write a single-sentence summary focused strictly "
        "on the key findings.\n"
        "Rules:\n"
        "- Focus on reported results or conclusions\n"
        "- Include effect direction where reported\n"
        "- If results are unclear or not reported, explicitly state this\n"
        "- Do not include the paper title\n"
        "- Do not use em dashes\n"
        "- Return exactly one sentence per abstract\n"
        "- Use markers 'Abstract 1:', 'Abstract 2:', etc.\n\n"
    )

    for i, a in enumerate(normalized, 1):
        prompt += f"Abstract {i}:\n{a}\n\n"

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    parts = re.split(
        r"Abstract \d+:\s*",
        response.choices[0].message.content.strip()
    )
    parts = [p.strip() for p in parts if p.strip()]

    if len(parts) == len(normalized):
        return parts

    # ---- fallback ----
    results = []
    for a in normalized:
        r = client.chat.completions.create(
            model=MODEL,
            messages=[{
                "role": "user",
                "content": f"Write a one-sentence findings-based summary:\n{a}"
            }],
            temperature=0.2,
        )
        results.append(r.choices[0].message.content.strip())

    return results

# ======================
# MAIN
# ======================

def main():
    input_file = select_excel_file()
    wb = load_workbook(input_file)

    sheets = select_sheets(wb)
    pubmed_col, summary_col = select_columns()

    # ---- collect abstracts ONCE ----
    abstract_map = {}

    print("\nFetching abstracts (for cost estimation and reuse)...")

    for sheet in sheets:
        ws = wb[sheet]
        for r in tqdm(range(1, ws.max_row + 1), desc=f"{sheet}", leave=False):
            if ws.cell(r, summary_col + 1).value:
                continue

            link = ws.cell(r, pubmed_col + 1).value
            if not link:
                continue

            pmid = extract_pmid(link)
            if not pmid:
                continue

            xml = fetch_abstract(pmid)
            abstract_map[(sheet, r)] = extract_abstract_text(xml)
            time.sleep(PUBMED_DELAY)

    abstracts = list(abstract_map.values())

    print("\nEstimating token usage and cost...")
    with tqdm(total=len(abstracts), desc="Estimating", unit="abstract") as pbar:
        in_tok, out_tok, est_cost = estimate_cost(abstracts)
        pbar.update(len(abstracts))

    print(
        f"\nEstimated tokens:"
        f"\n- Input:  {in_tok:,}"
        f"\n- Output: {out_tok:,}"
        f"\nEstimated cost: ${est_cost:.4f}"
    )

    while True:
        proceed = input("\nProceed? (y/n): ").strip().lower()
        if proceed == "y":
            break
        if proceed == "n":
            print("Aborted.")
            return
        print("Please enter 'y' or 'n'.")

    # ---- actual summarization ----
    for sheet in sheets:
        ws = wb[sheet]
        rows = [
            r for (s, r) in abstract_map
            if s == sheet
        ]

        for i in tqdm(range(0, len(rows), BATCH_SIZE), desc=f"{sheet}"):
            batch = rows[i:i + BATCH_SIZE]
            abstracts = [abstract_map[(sheet, r)] for r in batch]

            summaries = summarize_batch(abstracts)
            for r, s in zip(batch, summaries):
                ws.cell(r, summary_col + 1).value = s

    wb.save(input_file)
    print("\nDone.")

# ======================
# ENTRY
# ======================

if __name__ == "__main__":
    main()
