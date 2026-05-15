import requests

BASE_URL = "https://api.jikan.moe/v4"


def search_anime(query):
    try:
        response = requests.get(
            f"{BASE_URL}/anime",
            params={"q": query, "limit": 10}
        )

        data = response.json()

        return data.get("data", [])

    except Exception as e:
        print("API ERROR:", e)
        return []


def get_anime_details(mal_id):
    try:
        response = requests.get(f"{BASE_URL}/anime/{mal_id}")

        data = response.json()

        return data.get("data")

    except Exception as e:
        print("DETAIL ERROR:", e)
        return None