import requests


GITHUB_API_URL = "https://api.github.com"


def fetch_user_repositories(username: str):
    """
    Fetch all public repositories of a GitHub user.
    """

    url = f"{GITHUB_API_URL}/users/{username}/repos"

    response = requests.get(url)

    if response.status_code != 200:
        return None

    return response.json()
import requests

GITHUB_API_URL = "https://api.github.com"

def fetch_repository_contents(owner: str, repo: str, path: str = ""):
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/contents/{path}"

    print("GitHub URL:", url)

    response = requests.get(url)

    print("Status Code:", response.status_code)
    print("Response:", response.text)

    if response.status_code != 200:
        return None

    return response.json()

def fetch_file_content(download_url: str):
    """
    Download the raw content of a source file.
    """

    response = requests.get(download_url)

    if response.status_code != 200:
        return None

    return response.text