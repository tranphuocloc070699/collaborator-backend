# filename: call_user_api.py
import asyncio
import httpx

URL = "http://dev.userbe.tuoitre.vn/users/users/me/"

HEADERS = {
    "accept": "application/json",
    "user-token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MjQyLCJleHAiOjE3NjY1MzYyODN9.ms2iY5n42cyWskNcOoHmpe47Md0NeoGSu__jfo0et2U",
    "service-management-id": "collaborator-service",
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE4MTYwODMyMzJ9.fPz_XkNuS2VJsZZOcRkfbOFNcfQFkM8GPmrFfCP3s30",
}

async def main():
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            resp = await client.get(URL, headers=HEADERS)
            print("Status:", resp.status_code)
            print("Response:", resp.json())
        except httpx.HTTPError as e:
            print("Request failed:", e)

if __name__ == "__main__":
    asyncio.run(main())
