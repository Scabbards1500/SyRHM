import csv
import json
import os
from pathlib import Path

def csv_to_jsonl(input_csv: str, output_jsonl: str, delimiter: str = '\t') -> None:
    """
    Convert CSV/TSV to JSONL with custom field mapping and remove BOM if present.
    """
    with open(input_csv, newline='', encoding='utf-8-sig') as f_in, \
         open(output_jsonl, 'w', encoding='utf-8') as f_out:
        reader = csv.DictReader(f_in, delimiter=delimiter)
        count = 0
        for row in reader:
            # Map fields to the desired structure
            transformed_row = {
                "id":os.path.splitext(row["file_name"])[0],
                "img": row["file_name"],
                "labels": [
                    int(row["misogynous"]),
                    int(row["shaming"]),
                    int(row["stereotype"]),
                    int(row["objectification"]),
                    int(row["violence"])
                ],
                "text": row["Text Transcription"]
            }
            json.dump(transformed_row, f_out, ensure_ascii=False)
            f_out.write('\n')
            count += 1
    print(f"[?] Saved {count} records to {output_jsonl}")

if __name__ == "__main__":
    # ---------- paths ----------
    #train
    INPUT_CSV = r"C:\Users\87341\Desktop\llm\MAMI DATASET-20250623T080815Z-1-001\MAMI DATASET\training\TRAINING\training.csv"    # ? your source file
    OUT_JSONL = r"D:\PythonProject\SymbolEvolver\dataset\MAMI\train.jsonl"
    #test
    # INPUT_CSV = r"C:\Users\87341\Desktop\llm\MAMI DATASET-20250623T080815Z-1-001\MAMI DATASET\test\test\Test.csv"
    # OUT_JSONL = r"D:\PythonProject\SymbolEvolver\dataset\MAMI\test.jsonl"
    DELIM     = '\t'              # ? change to ',' if comma-separated
    # ---------- run ----------
    csv_to_jsonl(INPUT_CSV, OUT_JSONL, delimiter=DELIM)