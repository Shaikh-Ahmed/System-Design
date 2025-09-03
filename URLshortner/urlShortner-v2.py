import base62
import string
import random
import time

class URLShortener:
    def __init__(self, base_url="https://short.ly/"):
        self.base_url = base_url
        self.url_map = {}       # long_url -> (short_code, created_at)
        self.short_map = {}     # short_code -> (long_url, created_at)
        self.counter = 1        # global counter
        self.expiry_time = 7 * 24 * 3600  # 7 days in seconds
        self.alphabet = string.ascii_letters + string.digits  # Base62 set

    def _encode_base62_fixed(self, num, length=7):
        """Encode integer into Base62 and pad with random chars if too short."""
        encoded = base62.encode(num)
        if len(encoded) < length:
            pad_len = length - len(encoded)
            padding = ''.join(random.choice(self.alphabet) for _ in range(pad_len))
            encoded = encoded + padding  # append random chars
        return encoded[:length]  # ensure fixed length

    def shorten(self, long_url):
        """Shorten a URL into a fixed 7-character short code."""
        if long_url in self.url_map:
            short_code, _ = self.url_map[long_url]
            return self.base_url + short_code

        short_code = self._encode_base62_fixed(self.counter, 7)
        self.counter += 1

        timestamp = time.time()
        self.url_map[long_url] = (short_code, timestamp)
        self.short_map[short_code] = (long_url, timestamp)

        return self.base_url + short_code

    def expand(self, short_url):
        """Expand a short URL back to the original."""
        short_code = short_url.replace(self.base_url, "")
        entry = self.short_map.get(short_code)

        if not entry:
            return "URL not found"

        long_url, created_at = entry
        if time.time() - created_at > self.expiry_time:
            del self.short_map[short_code]
            del self.url_map[long_url]
            return "URL expired"

        return long_url

    def stats(self, short_url):
        """Retrieve metadata about a short URL."""
        short_code = short_url.replace(self.base_url, "")
        entry = self.short_map.get(short_code)
        if not entry:
            return {"error": "URL not found"}

        long_url, created_at = entry
        return {
            "long_url": long_url,
            "created_at": created_at,
            "expired": time.time() - created_at > self.expiry_time
        }


# Example usage
if __name__ == "__main__":
    shortener = URLShortener()
    s1 = shortener.shorten("https://github.com/Shaikh-Ahmed")
    print("Shortened:", s1)  # e.g., https://short.ly/bA3xQz1
    print("Expanded:", shortener.expand(s1))
    print("Stats:", shortener.stats(s1))
