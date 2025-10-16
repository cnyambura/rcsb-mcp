#!/usr/bin/env python3
"""
RCSB PDB MCP Server

This MCP server provides tools for interacting with the RCSB Protein Data Bank API.
It allows querying PDB entries, polymer entities, and downloading structure files.
"""

from fastmcp import FastMCP
from typing import Optional
import json
from rcsb_api import (
    get_entry_info,
    get_polymer_entity_info,
    download_pdb_file,
    rcsb_data_api_get
)

# Initialize FastMCP server
mcp = FastMCP("rcsb-pdb")


@mcp.tool()
def get_pdb_entry(pdb_id: str) -> str:
    """
    Get comprehensive information about a PDB entry.

    Args:
        pdb_id: The 4-character PDB identifier (e.g., '1ABC', '7BQY')

    Returns:
        JSON string containing entry information including:
        - Structure title and description
        - Experimental method (X-ray, NMR, Cryo-EM, etc.)
        - Resolution
        - Deposition and release dates
        - Authors and citation information
        - Organism source
    """
    data = get_entry_info(pdb_id)

    if data is None:
        return json.dumps({
            "error": f"Failed to retrieve information for PDB ID: {pdb_id}",
            "pdb_id": pdb_id
        })

    return json.dumps(data, indent=2)


@mcp.tool()
def get_polymer_entity(pdb_id: str, entity_id: str = "1") -> str:
    """
    Get information about a polymer entity (protein, DNA, RNA) within a PDB entry.

    Args:
        pdb_id: The 4-character PDB identifier (e.g., '1ABC')
        entity_id: The entity number within the structure (default: '1')

    Returns:
        JSON string containing polymer entity information including:
        - Molecule name and description
        - Sequence information
        - Molecular weight
        - Entity type (polypeptide, DNA, RNA, etc.)
        - Source organism
    """
    data = get_polymer_entity_info(pdb_id, entity_id)

    if data is None:
        return json.dumps({
            "error": f"Failed to retrieve polymer entity for {pdb_id}_{entity_id}",
            "pdb_id": pdb_id,
            "entity_id": entity_id
        })

    return json.dumps(data, indent=2)


@mcp.tool()
def download_structure_file(
    pdb_id: str,
    file_format: str = "pdb",
    output_dir: Optional[str] = None,
    filename: Optional[str] = None
) -> str:
    """
    Download a structure file from RCSB PDB.

    Args:
        pdb_id: The 4-character PDB identifier (e.g., '1ABC')
        file_format: Format to download. Options:
            - 'pdb': PDB format (default)
            - 'cif': mmCIF format
            - 'xml': PDBML/XML format
            - 'pdb.gz': Compressed PDB
            - 'cif.gz': Compressed mmCIF
            - 'xml.gz': Compressed XML
        output_dir: Directory to save the file (optional, defaults to current directory)
        filename: Custom filename (optional, uses PDB ID + extension by default)

    Returns:
        JSON string with download status and file path
    """
    file_path = download_pdb_file(pdb_id, file_format, output_dir, filename)

    if file_path is None:
        return json.dumps({
            "error": f"Failed to download {pdb_id} in format {file_format}",
            "pdb_id": pdb_id,
            "format": file_format
        })

    return json.dumps({
        "success": True,
        "pdb_id": pdb_id,
        "format": file_format,
        "file_path": file_path,
        "message": f"Successfully downloaded {pdb_id} to {file_path}"
    }, indent=2)


@mcp.tool()
def query_rcsb_api(endpoint: str, params: Optional[str] = None) -> str:
    """
    Make a custom query to the RCSB Data API.

    This is an advanced tool for accessing any RCSB Data API endpoint directly.

    Args:
        endpoint: API endpoint path (e.g., 'assembly/1ABC-1', 'uniprot/P12345')
        params: Optional JSON string of query parameters (e.g., '{"format": "json"}')

    Common endpoints:
        - entry/{pdb_id}: Entry-level information
        - polymer_entity/{pdb_id}_{entity_id}: Polymer entity info
        - assembly/{pdb_id}-{assembly_id}: Biological assembly info
        - nonpolymer_entity/{pdb_id}_{entity_id}: Small molecule/ligand info
        - uniprot/{uniprot_id}: UniProt cross-reference

    Returns:
        JSON string containing the API response
    """
    # Parse params if provided
    params_dict = None
    if params:
        try:
            params_dict = json.loads(params)
        except json.JSONDecodeError:
            return json.dumps({
                "error": "Invalid JSON format for params parameter",
                "params": params
            })

    data = rcsb_data_api_get(endpoint, params=params_dict)

    if data is None:
        return json.dumps({
            "error": f"Failed to query endpoint: {endpoint}",
            "endpoint": endpoint
        })

    return json.dumps(data, indent=2)


@mcp.tool()
def search_pdb_by_organism(organism: str) -> str:
    """
    Get information about how to search for PDB entries by organism.

    This tool provides guidance on using the RCSB search API to find structures
    from specific organisms.

    Args:
        organism: Organism name (e.g., 'Homo sapiens', 'E. coli')

    Returns:
        Instructions and example queries for searching by organism
    """
    return json.dumps({
        "message": "To search by organism, use the RCSB Search API",
        "organism": organism,
        "instructions": {
            "api_endpoint": "https://search.rcsb.org/rcsbsearch/v2/query",
            "example_query": {
                "query": {
                    "type": "terminal",
                    "service": "text",
                    "parameters": {
                        "attribute": "rcsb_entity_source_organism.taxonomy_lineage.name",
                        "operator": "exact_match",
                        "value": organism
                    }
                },
                "return_type": "entry",
                "request_options": {
                    "results_content_type": ["experimental"],
                    "return_all_hits": True
                }
            },
            "note": "The RCSB Search API requires POST requests. Use a tool like curl or requests to query it."
        }
    }, indent=2)


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
