import httpx
from typing import Dict, Any, Optional
import asyncio


async def make_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    params: Optional[Dict[str, Any]] = None,
    data: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
    retries: int = 3
) -> Optional[Dict[str, Any]]:
    """
    Make HTTP request with retry logic
    """
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=data
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            if attempt == retries - 1:
                print(f"Request failed after {retries} attempts: {str(e)}")
                return None
            await asyncio.sleep(2 ** attempt)  # Exponential backoff


async def download_file(url: str, file_path: str) -> bool:
    """
    Download file from URL
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()

            with open(file_path, 'wb') as f:
                f.write(response.content)

            return True

    except Exception as e:
        print(f"Failed to download file: {str(e)}")
        return False