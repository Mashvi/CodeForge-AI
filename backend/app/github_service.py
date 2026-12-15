
import requests

GITHUB_API_URL = "https://api.github.com"

SESSION = requests.Session()
SESSION.headers.update({
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "CodeForge-AI"
})

TIMEOUT = (5, 20)

MAX_PAGES = 10
MAX_FILES = 100
MAX_FILE_SIZE = 500_000  # 500 KB


def fetch_user_repositories(username: str):
    """Fetch public repositories with pagination."""

    repositories = []

    try:
        for page in range(1, MAX_PAGES + 1):
            response = SESSION.get(
                f"{GITHUB_API_URL}/users/{username}/repos",
                params={
                    "per_page": 100,
                    "page": page,
                    "sort": "updated"
                },
                timeout=TIMEOUT
            )

            if response.status_code == 404:
                return None

            response.raise_for_status()

            batch = response.json()

            if not batch:
                break

            repositories.extend(batch)

            if len(batch) < 100:
                break

        return repositories

    except requests.RequestException as exc:
        raise RuntimeError(
            f"GitHub repository request failed: {exc}"
        ) from exc


def get_repository_files(owner: str, repo: str, path: str = ""):
    """Recursively fetch Python source files, up to MAX_FILES."""

    files = []

    def scan_directory(directory_path: str):
        if len(files) >= MAX_FILES:
            return

        url = (
            f"{GITHUB_API_URL}/repos/"
            f"{owner}/{repo}/contents/{directory_path}"
        )

        try:
            response = SESSION.get(url, timeout=TIMEOUT)
            response.raise_for_status()
            items = response.json()

            if not isinstance(items, list):
                return

            for item in items:
                if len(files) >= MAX_FILES:
                    break

                item_type = item.get("type")
                item_path = item.get("path", "")

                if item_type == "dir":
                    scan_directory(item_path)

                elif (
                    item_type == "file"
                    and item.get("name", "").endswith(".py")
                    and item.get("download_url")
                    and item.get("size", 0) <= MAX_FILE_SIZE
                ):
                    files.append(item)

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Unable to retrieve repository files: {exc}"
            ) from exc

    scan_directory(path)
    return files


def get_file_content(download_url: str):
    """Download source-code content with a size limit."""

    try:
        response = SESSION.get(
            download_url,
            timeout=TIMEOUT,
            stream=True
        )

        response.raise_for_status()

        content_length = response.headers.get("Content-Length")

        if content_length and int(content_length) > MAX_FILE_SIZE:
            return None

        chunks = []
        total_size = 0

        for chunk in response.iter_content(chunk_size=8192):
            if not chunk:
                continue

            total_size += len(chunk)

            if total_size > MAX_FILE_SIZE:
                return None

            chunks.append(chunk)

        return b"".join(chunks).decode("utf-8", errors="replace")

    except (requests.RequestException, ValueError) as exc:
        raise RuntimeError(
            f"Unable to download source file: {exc}"
        ) from exc
