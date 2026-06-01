import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag

try:
    import cloudscraper
except ImportError:
    cloudscraper = None

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


def strip_www(host):
    host = host.lower()
    return host[4:] if host.startswith("www.") else host


def same_host(host1, host2):
    return strip_www(host1) == strip_www(host2)


def crawl_website(start_url, max_pages=5):
    visited = set()
    pages_content = []

    start_url = start_url.strip()
    parsed_start = urlparse(start_url)
    if not parsed_start.scheme:
        start_url = f"https://{start_url}"
        parsed_start = urlparse(start_url)

    if parsed_start.scheme not in ("http", "https") or not parsed_start.netloc:
        raise ValueError("Invalid start URL")

    primary_host = parsed_start.netloc

    def normalize_url(link, base_url):
        if not link:
            return None

        full_url = urljoin(base_url, link)
        full_url, _ = urldefrag(full_url)
        parsed = urlparse(full_url)

        if parsed.scheme not in ("http", "https"):
            return None

        if not parsed.netloc or not same_host(parsed.netloc, primary_host):
            return None

        normalized = parsed._replace(fragment="").geturl()
        if normalized.endswith("/") and normalized != f"{parsed.scheme}://{parsed.netloc}/":
            normalized = normalized.rstrip("/")

        return normalized

    def fetch_url(url):
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9"
        }

        response = None
        try:
            if cloudscraper is not None:
                scraper = cloudscraper.create_scraper()
                response = scraper.get(url, timeout=30, allow_redirects=True, headers=headers)
            else:
                response = requests.get(
                    url,
                    timeout=15,
                    headers=headers,
                    allow_redirects=True
                )
        except requests.RequestException as exc:
            raise RuntimeError(f"HTTP request failed: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Enhanced fetch failed: {exc}") from exc

        text_lower = response.text.lower()
        is_cloudflare_blocked = (
            response.status_code in {403, 503}
            and (
                "attention required" in text_lower
                or ("cloudflare" in text_lower and "challenge" in text_lower)
                or "just a moment" in text_lower
            )
        )

        if is_cloudflare_blocked and sync_playwright is not None:
            try:
                print(f"Cloudflare detected, using Playwright for {url}")
                with sync_playwright() as p:
                    browser = p.chromium.launch(
                        headless=True,
                        args=[
                            "--disable-blink-features=AutomationControlled",
                            "--disable-dev-shm-usage",
                        ]
                    )
                    page = browser.new_page()
                    page.add_init_script("""
                        Object.defineProperty(navigator, 'webdriver', {
                            get: () => false,
                        });
                    """)
                    page.goto(url, wait_until="networkidle", timeout=60000)
                    page.wait_for_timeout(3000)
                    html_content = page.content()
                    browser.close()

                    class PlaywrightResponse:
                        def __init__(self, html, url):
                            self.text = html
                            self.url = url
                            self.status_code = 200
                            self.headers = {"Content-Type": "text/html; charset=UTF-8"}

                    response = PlaywrightResponse(html_content, page.url)
            except Exception as e:
                print(f"Playwright fallback failed for {url}: {e}")

        return response

    def crawl(url, base_url=None):
        if base_url is None:
            base_url = start_url

        normalized_url = normalize_url(url, base_url)
        if not normalized_url or normalized_url in visited or len(visited) >= max_pages:
            return

        try:
            response = fetch_url(normalized_url)
            final_url = response.url
            final_url, _ = urldefrag(final_url)
            final_url = final_url.rstrip("/") if final_url != "" else final_url

            if not final_url:
                return

            if not same_host(urlparse(final_url).netloc, primary_host):
                return

            normalized_url = normalize_url(final_url, normalized_url)
            if not normalized_url or normalized_url in visited:
                return

            visited.add(normalized_url)

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                return

            soup = BeautifulSoup(response.text, "html.parser")

            for tag in soup(["script", "style", "nav", "footer"]):
                tag.decompose()

            text = soup.get_text(" ", strip=True)

            if len(text) > 100:
                pages_content.append(
                    {
                        "url": normalized_url,
                        "content": text
                    }
                )

            links = soup.find_all("a", href=True)
            for link in links:
                crawl(link["href"], base_url=normalized_url)

        except Exception as e:
            if normalized_url == start_url or not pages_content:
                raise
            print(f"Crawl error for {normalized_url}: {e}")

    crawl(start_url)

    return pages_content