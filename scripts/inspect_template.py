"""Inspect DOCX template structure to identify fillable fields."""

from docx import Document
from pathlib import Path

template_path = "/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/ACQ DOCUMENT TEMPLATES/A - ACQUISITION PLANNING/A04 SOW/SOW - SUPPLIES.docx"

print("=" * 80)
print("TEMPLATE INSPECTION: SOW - SUPPLIES.docx")
print("=" * 80)

# Load the template
doc = Document(template_path)

print(f"\n📄 Document Statistics:")
print(f"   Paragraphs: {len(doc.paragraphs)}")
print(f"   Tables: {len(doc.tables)}")
print(f"   Sections: {len(doc.sections)}")

# Extract all text and look for fillable fields
print("\n" + "=" * 80)
print("PARAGRAPH CONTENT (showing first 100 chars of each):")
print("=" * 80)

for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if text:
        # Show paragraphs with potential field markers
        preview = text[:100] + "..." if len(text) > 100 else text

        # Highlight potential fillable fields
        if any(marker in text for marker in ['[', '{', '_____', 'XXX', 'TBD', '<', '###']):
            print(f"\n{i:3d}: 🔵 FIELD: {preview}")
        else:
            print(f"{i:3d}: {preview}")

# Check tables for fillable fields
if doc.tables:
    print("\n" + "=" * 80)
    print("TABLE CONTENT:")
    print("=" * 80)

    for table_idx, table in enumerate(doc.tables):
        print(f"\n📊 Table {table_idx + 1}:")
        print(f"   Rows: {len(table.rows)}")
        print(f"   Columns: {len(table.columns)}")

        # Show first few rows
        for row_idx, row in enumerate(table.rows[:5]):
            cells_text = " | ".join([cell.text.strip()[:30] for cell in row.cells])
            if cells_text:
                print(f"   Row {row_idx}: {cells_text}")

# Look for specific patterns
print("\n" + "=" * 80)
print("IDENTIFIED FIELD PATTERNS:")
print("=" * 80)

all_text = "\n".join([p.text for p in doc.paragraphs])

patterns = {
    "Brackets []": all_text.count('['),
    "Curly braces {}": all_text.count('{'),
    "Underscores _____": all_text.count('_____'),
    "XXX markers": all_text.count('XXX'),
    "TBD markers": all_text.count('TBD'),
    "Angle brackets <>": all_text.count('<'),
    "Hash markers ###": all_text.count('###'),
}

for pattern, count in patterns.items():
    if count > 0:
        print(f"   {pattern}: {count} occurrences")

print("\n" + "=" * 80)
print("TEMPLATE STRUCTURE COMPLETE")
print("=" * 80)
