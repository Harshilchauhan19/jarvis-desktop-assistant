import webbrowser
import urllib.parse



class BrowserService:
    """Service to launch web pages and handle online search queries."""

    # Website shortcuts mapping
    QUICK_LINKS = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "github": "https://www.github.com",
        "wikipedia": "https://www.wikipedia.org",
        "reddit": "https://www.reddit.com",
        "stackoverflow": "https://stackoverflow.com",
        "chatgpt": "https://chat.openai.com",
        "gmail": "https://mail.google.com"
    }

    @staticmethod
    def open_url(url: str) -> str:
        """Opens a specific URL in default system browser."""
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        try:
            webbrowser.open(url)
            return f"Opening {url}, sir."
        except Exception as e:
            return f"Unable to open web page: {str(e)}"

    @classmethod
    def open_website(cls, site_name: str) -> str:
        """Opens a shortcut website by name if known, else searches for it."""
        key = site_name.lower().strip()
        if key in cls.QUICK_LINKS:
            webbrowser.open(cls.QUICK_LINKS[key])
            return f"Opening {key.capitalize()}, sir."
        else:
            return cls.search_google(site_name)

    @staticmethod
    def search_google(query: str) -> str:
        """Performs a Google web search for query."""
        encoded = urllib.parse.quote_plus(query.strip())
        search_url = f"https://www.google.com/search?q={encoded}"
        webbrowser.open(search_url)
        return f"Searching Google for '{query}', sir."

    @staticmethod
    def search_youtube(query: str) -> str:
        """Performs a YouTube search for query."""
        encoded = urllib.parse.quote_plus(query.strip())
        search_url = f"https://www.youtube.com/results?search_query={encoded}"
        webbrowser.open(search_url)
        return f"Searching YouTube for '{query}', sir."

    @staticmethod
    def search_wikipedia(query: str) -> str:
        """Performs a Wikipedia search for query."""
        encoded = urllib.parse.quote_plus(query.strip())
        search_url = f"https://en.wikipedia.org/wiki/Special:Search?search={encoded}"
        webbrowser.open(search_url)
        return f"Searching Wikipedia for '{query}', sir."
