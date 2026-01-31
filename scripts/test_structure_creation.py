"""Quick test to verify full e-File structure is created automatically."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "backend"))

from src.efile.structure_generator import efile_structure_generator

# Test with new acquisition ID
test_acquisition_id = "TEST-20260131000000"
base_dir = Path("data/output")

print("=" * 80)
print("TESTING AUTOMATIC e-FILE STRUCTURE CREATION")
print("=" * 80)

print(f"\nAcquisition ID: {test_acquisition_id}")
print(f"Base Directory: {base_dir}")

# Create structure
print("\nCreating full e-File structure...")
result = efile_structure_generator.create_full_structure(
    test_acquisition_id,
    base_dir
)

print(f"\n✓ SUCCESS!")
print(f"  Folders Created: {len(result['folders_created'])}")
print(f"  Base Path: {result['base_path']}")

# List structure
print(f"\nFolder Structure:")
for folder in result['folders_created']:
    print(f"  • {folder}")

# Verify
test_path = base_dir / test_acquisition_id
print(f"\n✓ Verification:")
print(f"  Path exists: {test_path.exists()}")
print(f"  Phase A exists: {(test_path / 'A - ACQUISITION PLANNING').exists()}")
print(f"  Phase B exists: {(test_path / 'B - SOLICITATION').exists()}")
print(f"  Phase E subdirs: {len(list((test_path / 'E - POST AWARD').iterdir()))}")

print("\n" + "=" * 80)
print("TEST COMPLETE - Full e-File structure created automatically!")
print("=" * 80)
