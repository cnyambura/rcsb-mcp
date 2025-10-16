#!/usr/bin/env python3
"""
Test script for RCSB MCP Server

This script tests the underlying API functions to ensure they work correctly.
"""

import json
from rcsb_api import (
    get_entry_info,
    get_polymer_entity_info,
    download_pdb_file,
    rcsb_data_api_get
)


def test_get_pdb_entry():
    """Test getting PDB entry information."""
    print("=" * 60)
    print("TEST 1: Getting PDB entry information for 4HHB (Hemoglobin)")
    print("=" * 60)

    data = get_entry_info("4HHB")

    if data is None:
        print(f"❌ Error: Failed to retrieve entry information")
        return False

    print("✓ Successfully retrieved entry information")

    # Print some key fields
    if "struct" in data and "title" in data["struct"]:
        print(f"  Title: {data['struct']['title']}")

    if "exptl" in data and len(data["exptl"]) > 0:
        print(f"  Method: {data['exptl'][0].get('method', 'N/A')}")

    print()
    return True


def test_get_polymer_entity():
    """Test getting polymer entity information."""
    print("=" * 60)
    print("TEST 2: Getting polymer entity information for 4HHB_1")
    print("=" * 60)

    data = get_polymer_entity_info("4HHB", "1")

    if data is None:
        print(f"❌ Error: Failed to retrieve polymer entity information")
        return False

    print("✓ Successfully retrieved polymer entity information")

    # Print some key fields
    if "entity_poly" in data and "pdbx_description" in data["entity_poly"]:
        print(f"  Description: {data['entity_poly']['pdbx_description']}")

    if "rcsb_polymer_entity" in data and "formula_weight" in data["rcsb_polymer_entity"]:
        weight = data["rcsb_polymer_entity"]["formula_weight"]
        print(f"  Molecular weight: {weight:.2f} Da")

    print()
    return True


def test_query_rcsb_api():
    """Test custom API query."""
    print("=" * 60)
    print("TEST 3: Custom API query for assembly/4HHB/1")
    print("=" * 60)

    data = rcsb_data_api_get("assembly/4HHB/1")

    if data is None:
        print(f"❌ Error: Failed to retrieve assembly information")
        return False

    print("✓ Successfully retrieved assembly information")

    # Print some key fields
    if "rcsb_assembly_info" in data:
        info = data["rcsb_assembly_info"]
        if "assembly_id" in info:
            print(f"  Assembly ID: {info['assembly_id']}")

    print()
    return True


def test_download_structure_file():
    """Test downloading a structure file."""
    print("=" * 60)
    print("TEST 4: Downloading structure file for 4HHB (PDB format)")
    print("=" * 60)

    file_path = download_pdb_file("4HHB", "pdb", filename="test_4HHB.pdb")

    if file_path is None:
        print(f"❌ Error: Failed to download structure file")
        return False

    print("✓ Successfully downloaded structure file")
    print(f"  File path: {file_path}")

    print()
    return True


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("RCSB MCP Server Test Suite")
    print("=" * 60 + "\n")

    tests = [
        test_get_pdb_entry,
        test_get_polymer_entity,
        test_query_rcsb_api,
        test_download_structure_file
    ]

    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"❌ Test failed with exception: {e}\n")
            results.append(False)

    # Print summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("✓ All tests passed!")
    else:
        print(f"❌ {total - passed} test(s) failed")

    print()


if __name__ == "__main__":
    main()
