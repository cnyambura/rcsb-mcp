import os
from dotenv import load_dotenv
import requests
import asyncio
import aiohttp
from typing import Dict, Optional, Any, Union
from pathlib import Path

load_dotenv()

# Base URL for RCSB Data API
RCSB_DATA_API_BASE = "https://data.rcsb.org/rest/v1/core"
# Base URL for RCSB file downloads
RCSB_FILES_BASE = "https://files.rcsb.org/download"


def rcsb_data_api_get(endpoint: str, params: Optional[Dict[str, Any]] = None, 
                      headers: Optional[Dict[str, str]] = None) -> Optional[Dict[str, Any]]:
    """
    Make a synchronous HTTP GET request to the RCSB Data API.
    
    Args:
        endpoint (str): The API endpoint path (e.g., 'entry/1ABC')
        params (Dict[str, Any], optional): Query parameters to include in the request
        headers (Dict[str, str], optional): Additional headers for the request
        
    Returns:
        Optional[Dict[str, Any]]: JSON response data or None if request fails
        
    Example:
        # Get entry information for PDB ID 1ABC
        data = rcsb_data_api_get('entry/1ABC')
        
        # Get polymer entity information
        data = rcsb_data_api_get('polymer_entity/1ABC_1')
    """
    # Ensure endpoint doesn't start with slash
    endpoint = endpoint.lstrip('/')
    
    # Construct full URL
    url = f"{RCSB_DATA_API_BASE}/{endpoint}"
    
    # Set default headers
    default_headers = {
        'Accept': 'application/json',
        'User-Agent': 'RCSB-API-Client/1.0'
    }
    
    # Merge with provided headers
    if headers:
        default_headers.update(headers)
    
    try:
        response = requests.get(url, headers=default_headers, params=params, timeout=30)
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error making request to {url}: {e}")
        return None
    except ValueError as e:
        print(f"Error parsing JSON response: {e}")
        return None


async def rcsb_data_api_get_async(endpoint: str, params: Optional[Dict[str, Any]] = None,
                                  headers: Optional[Dict[str, str]] = None) -> Optional[Dict[str, Any]]:
    """
    Make an asynchronous HTTP GET request to the RCSB Data API.
    
    Args:
        endpoint (str): The API endpoint path (e.g., 'entry/1ABC')
        params (Dict[str, Any], optional): Query parameters to include in the request
        headers (Dict[str, str], optional): Additional headers for the request
        
    Returns:
        Optional[Dict[str, Any]]: JSON response data or None if request fails
        
    Example:
        # Get entry information for PDB ID 1ABC
        data = await rcsb_data_api_get_async('entry/1ABC')
        
        # Get polymer entity information with parameters
        params = {'format': 'json'}
        data = await rcsb_data_api_get_async('polymer_entity/1ABC_1', params=params)
    """
    # Ensure endpoint doesn't start with slash
    endpoint = endpoint.lstrip('/')
    
    # Construct full URL
    url = f"{RCSB_DATA_API_BASE}/{endpoint}"
    
    # Set default headers
    default_headers = {
        'Accept': 'application/json',
        'User-Agent': 'RCSB-API-Client/1.0'
    }
    
    # Merge with provided headers
    if headers:
        default_headers.update(headers)
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=default_headers, params=params, timeout=30) as response:
                response.raise_for_status()  # Raise an exception for bad status codes
                return await response.json()
    except aiohttp.ClientError as e:
        print(f"Error making async request to {url}: {e}")
        return None
    except ValueError as e:
        print(f"Error parsing JSON response: {e}")
        return None


def download_pdb_file(pdb_id: str, file_format: str = 'pdb', output_dir: Optional[str] = None, 
                      filename: Optional[str] = None) -> Optional[str]:
    """
    Download a PDB file from the RCSB files server.
    
    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        file_format (str): File format - 'pdb', 'cif', 'xml', 'pdb1', 'cif.gz', 'pdb.gz', 'xml.gz'
        output_dir (str, optional): Directory to save the file. Defaults to current directory
        filename (str, optional): Custom filename. If not provided, uses PDB ID + format extension
        
    Returns:
        Optional[str]: Path to the downloaded file or None if download fails
        
    Available formats:
        - 'pdb': PDB format (.pdb)
        - 'cif': mmCIF format (.cif) 
        - 'xml': PDBML/XML format (.xml)
        - 'pdb1': PDB format bundle (.pdb1)
        - 'cif.gz': Compressed mmCIF (.cif.gz)
        - 'pdb.gz': Compressed PDB (.pdb.gz)
        - 'xml.gz': Compressed XML (.xml.gz)
        
    Example:
        # Download PDB file
        filepath = download_pdb_file('1ABC', 'pdb')
        
        # Download compressed mmCIF to specific directory
        filepath = download_pdb_file('1ABC', 'cif.gz', output_dir='/path/to/files')
        
        # Download with custom filename
        filepath = download_pdb_file('1ABC', 'pdb', filename='my_protein.pdb')
    """
    pdb_id = pdb_id.upper()
    
    # Map format to file extension and URL suffix
    format_map = {
        'pdb': '.pdb',
        'cif': '.cif', 
        'xml': '.xml',
        'pdb1': '.pdb1',
        'cif.gz': '.cif.gz',
        'pdb.gz': '.pdb.gz', 
        'xml.gz': '.xml.gz'
    }
    
    if file_format not in format_map:
        print(f"Unsupported format: {file_format}. Available formats: {list(format_map.keys())}")
        return None
    
    # Construct download URL
    url = f"{RCSB_FILES_BASE}/{pdb_id}{format_map[file_format]}"
    
    # Determine output directory
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = Path.cwd()
    
    # Determine filename
    if filename:
        if not filename.endswith(format_map[file_format]):
            print(f"Warning: filename '{filename}' doesn't match format '{file_format}'")
        file_path = output_path / filename
    else:
        file_path = output_path / f"{pdb_id}{format_map[file_format]}"
    
    try:
        print(f"Downloading {pdb_id} ({file_format}) from {url}...")
        
        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()
        
        # Check if the response is actually a PDB file (not an error page)
        content_type = response.headers.get('content-type', '').lower()
        if 'text/html' in content_type:
            print(f"Error: PDB ID {pdb_id} not found or invalid format {file_format}")
            return None
        
        # Write file in chunks to handle large files efficiently
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = file_path.stat().st_size
        print(f"Successfully downloaded {pdb_id} to {file_path} ({file_size:,} bytes)")
        return str(file_path)
        
    except requests.exceptions.RequestException as e:
        print(f"Error downloading {pdb_id}: {e}")
        return None
    except IOError as e:
        print(f"Error writing file {file_path}: {e}")
        return None


async def download_pdb_file_async(pdb_id: str, file_format: str = 'pdb', output_dir: Optional[str] = None,
                                  filename: Optional[str] = None) -> Optional[str]:
    """
    Asynchronously download a PDB file from the RCSB files server.
    
    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        file_format (str): File format - 'pdb', 'cif', 'xml', 'pdb1', 'cif.gz', 'pdb.gz', 'xml.gz'
        output_dir (str, optional): Directory to save the file. Defaults to current directory
        filename (str, optional): Custom filename. If not provided, uses PDB ID + format extension
        
    Returns:
        Optional[str]: Path to the downloaded file or None if download fails
        
    Example:
        # Download PDB file asynchronously
        filepath = await download_pdb_file_async('1ABC', 'pdb')
        
        # Download multiple files concurrently
        tasks = [
            download_pdb_file_async('1ABC', 'pdb'),
            download_pdb_file_async('2XYZ', 'cif'),
        ]
        results = await asyncio.gather(*tasks)
    """
    pdb_id = pdb_id.upper()
    
    # Map format to file extension and URL suffix
    format_map = {
        'pdb': '.pdb',
        'cif': '.cif',
        'xml': '.xml', 
        'pdb1': '.pdb1',
        'cif.gz': '.cif.gz',
        'pdb.gz': '.pdb.gz',
        'xml.gz': '.xml.gz'
    }
    
    if file_format not in format_map:
        print(f"Unsupported format: {file_format}. Available formats: {list(format_map.keys())}")
        return None
    
    # Construct download URL
    url = f"{RCSB_FILES_BASE}/{pdb_id}{format_map[file_format]}"
    
    # Determine output directory
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = Path.cwd()
    
    # Determine filename
    if filename:
        if not filename.endswith(format_map[file_format]):
            print(f"Warning: filename '{filename}' doesn't match format '{file_format}'")
        file_path = output_path / filename
    else:
        file_path = output_path / f"{pdb_id}{format_map[file_format]}"
    
    try:
        print(f"Downloading {pdb_id} ({file_format}) from {url}...")
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as response:
                response.raise_for_status()
                
                # Check if the response is actually a PDB file (not an error page)
                content_type = response.headers.get('content-type', '').lower()
                if 'text/html' in content_type:
                    print(f"Error: PDB ID {pdb_id} not found or invalid format {file_format}")
                    return None
                
                # Write file in chunks to handle large files efficiently
                with open(file_path, 'wb') as f:
                    async for chunk in response.content.iter_chunked(8192):
                        f.write(chunk)
        
        file_size = file_path.stat().st_size
        print(f"Successfully downloaded {pdb_id} to {file_path} ({file_size:,} bytes)")
        return str(file_path)
        
    except aiohttp.ClientError as e:
        print(f"Error downloading {pdb_id}: {e}")
        return None
    except IOError as e:
        print(f"Error writing file {file_path}: {e}")
        return None


# Convenience functions for common RCSB Data API endpoints

def get_entry_info(pdb_id: str) -> Optional[Dict[str, Any]]:
    """
    Get entry information for a specific PDB ID.
    
    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        
    Returns:
        Optional[Dict[str, Any]]: Entry information or None if not found
    """
    return rcsb_data_api_get(f'entry/{pdb_id.upper()}')


def get_polymer_entity_info(pdb_id: str, entity_id: str = '1') -> Optional[Dict[str, Any]]:
    """
    Get polymer entity information for a specific PDB ID and entity.

    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        entity_id (str): The entity ID (default: '1')

    Returns:
        Optional[Dict[str, Any]]: Polymer entity information or None if not found
    """
    return rcsb_data_api_get(f'polymer_entity/{pdb_id.upper()}/{entity_id}')


async def get_entry_info_async(pdb_id: str) -> Optional[Dict[str, Any]]:
    """
    Get entry information for a specific PDB ID (async version).
    
    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        
    Returns:
        Optional[Dict[str, Any]]: Entry information or None if not found
    """
    return await rcsb_data_api_get_async(f'entry/{pdb_id.upper()}')


async def get_polymer_entity_info_async(pdb_id: str, entity_id: str = '1') -> Optional[Dict[str, Any]]:
    """
    Get polymer entity information for a specific PDB ID and entity (async version).

    Args:
        pdb_id (str): The PDB ID (e.g., '1ABC')
        entity_id (str): The entity ID (default: '1')

    Returns:
        Optional[Dict[str, Any]]: Polymer entity information or None if not found
    """
    return await rcsb_data_api_get_async(f'polymer_entity/{pdb_id.upper()}/{entity_id}')


# Legacy function - kept for backwards compatibility but fixed
async def rcsb_api_request(url: str, headers: Dict[str, str], params: Dict[str, str]) -> Optional[Dict]:
    """
    Legacy async function for making requests. Use rcsb_data_api_get_async instead.
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params, timeout=30) as response:
                response.raise_for_status()
                return await response.json()
    except Exception as e:
        print(f"Error in legacy API request: {e}")
        return None


# Example usage
if __name__ == "__main__":
    # Example 1: Get entry information synchronously
    print("Getting entry information for PDB ID 1ABC...")
    entry_data = get_entry_info('1ABC')
    if entry_data:
        print(f"Entry title: {entry_data.get('struct', {}).get('title', 'N/A')}")
    
    # Example 2: Get polymer entity information synchronously
    print("\nGetting polymer entity information...")
    polymer_data = get_polymer_entity_info('1ABC')
    if polymer_data:
        print(f"Entity description: {polymer_data.get('entity_poly', {}).get('pdbx_description', 'N/A')}")
    
    # Example 3: Custom endpoint usage
    print("\nMaking custom API call...")
    custom_data = rcsb_data_api_get('assembly/1ABC-1')
    if custom_data:
        print("Assembly data retrieved successfully")
    
    # Example 4: Download PDB file
    print("\nDownloading PDB file...")
    pdb_file_path = download_pdb_file('1ABC', 'pdb')
    if pdb_file_path:
        print(f"PDB file saved to: {pdb_file_path}")
    
    # Example 5: Download compressed mmCIF file
    print("\nDownloading compressed mmCIF file...")
    cif_file_path = download_pdb_file('1ABC', 'cif.gz', output_dir='./downloads')
    if cif_file_path:
        print(f"mmCIF file saved to: {cif_file_path}")
    
    # Example 6: Async usage (API + downloads)
    async def async_example():
        print("\nAsync examples:")
        
        # Get entry data asynchronously
        entry_data = await get_entry_info_async('1ABC')
        if entry_data:
            print(f"Async entry title: {entry_data.get('struct', {}).get('title', 'N/A')}")
        
        # Download file asynchronously
        print("Downloading PDB file asynchronously...")
        async_pdb_path = await download_pdb_file_async('1ABC', 'pdb', filename='async_1ABC.pdb')
        if async_pdb_path:
            print(f"Async PDB file saved to: {async_pdb_path}")
        
        # Download multiple files concurrently
        print("Downloading multiple files concurrently...")
        download_tasks = [
            download_pdb_file_async('1ABC', 'pdb'),
            download_pdb_file_async('1ABC', 'cif'),
        ]
        results = await asyncio.gather(*download_tasks, return_exceptions=True)
        for i, result in enumerate(results):
            if isinstance(result, str):
                print(f"Concurrent download {i+1} completed: {result}")
            else:
                print(f"Concurrent download {i+1} failed: {result}")
    
    # Run async example
    asyncio.run(async_example())