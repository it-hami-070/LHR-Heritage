"""Wikimedia Commons photo downloader for LHR Heritage.

Run from the project root:   python tools/download_images.py
(or double-click download_photos.bat on Windows).  Uses only the Python standard library.

Downloads only JPEG photographs whose Commons metadata identifies a reusable
licence (Public domain, CC0, CC BY or CC BY-SA). Each successful image is
recorded in static/images/photos/credits.json so the application can import it
into SQLite on its next start.  Safe to re-run: finished photos are skipped.
"""

from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PHOTO_DIR = Path(__file__).resolve().parent.parent / "static" / "images" / "photos"
API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia asks every client to identify itself and give a way to be contacted.
# Replace the URL below with your own repository address.
USER_AGENT = ("LHRHeritage/1.2 (https://github.com/lhr-heritage/lhr-heritage; "
              "educational heritage archive) python-urllib")
# Wikimedia only serves thumbnails at a fixed set of widths; any other width
# (for example 1400) can be refused with HTTP 429.  1280 is one of the standard widths.
THUMB_WIDTH = 1280

# filename stem, exact database place name (blank means no linked place),
# gallery section, display title, search queries, title phrases to prefer.
WANTED = [
    ("lahore-fort", "Lahore Fort", "Landmarks", "Lahore Fort",
     ["Lahore Fort Pakistan", "Lahore Fort Alamgiri Gate"], ["lahore fort", "alamgiri"]),
    ("badshahi", "Badshahi Mosque", "Landmarks", "Badshahi Mosque",
     ["Badshahi Mosque Lahore Pakistan"], ["badshahi mosque"]),
    ("shalimar", "Shalimar Gardens", "Landmarks", "Shalimar Gardens",
     ["Shalimar Gardens Lahore Pakistan"], ["shalimar garden"]),
    ("wazir-khan", "Wazir Khan Mosque", "Architecture", "Wazir Khan Mosque",
     ["Wazir Khan Mosque Lahore Pakistan"], ["wazir khan"]),
    ("delhi-gate", "Delhi Gate", "Landmarks", "Delhi Gate",
     ["Delhi Gate Walled City Lahore Pakistan"], ["delhi gate"]),
    ("shahi-hammam", "Shahi Hammam", "Architecture", "Shahi Hammam",
     ["Shahi Hammam Lahore Pakistan"], ["shahi hammam", "royal bath"]),
    ("maryam-zamani", "Masjid Mariyam Zamani", "Architecture", "Masjid Mariyam Zamani",
     ["Maryam Zamani Mosque Lahore", "Begum Shahi Mosque Lahore"],
     ["maryam zamani", "begum shahi"]),
    ("lahore-museum", "Lahore Museum", "Landmarks", "Lahore Museum",
     ["Lahore Museum building Pakistan"], ["lahore museum"]),
    ("jahangir-tomb", "Tomb of Jahangir", "Architecture", "Tomb of Jahangir",
     ["Tomb of Jahangir Lahore Pakistan"], ["tomb of jahangir", "jahangir tomb"]),
    ("asif-khan-tomb", "Tomb of Asif Khan", "Architecture", "Tomb of Asif Khan",
     ["Tomb of Asif Khan Lahore Pakistan"], ["asif khan"]),
    ("chauburji", "Chauburji", "Landmarks", "Chauburji",
     ["Chauburji Lahore Pakistan"], ["chauburji"]),
    ("minar", "Minar-e-Pakistan", "Landmarks", "Minar-e-Pakistan",
     ["Minar e Pakistan Lahore"], ["minar-e-pakistan", "minar e pakistan"]),
    ("old-street", "", "Old Lahore Streets", "A street in the Walled City",
     ["Walled City Lahore street Pakistan", "Old Lahore street"],
     ["walled city", "old lahore", "lahore street"]),
    ("food-street", "", "Cultural Heritage", "Fort Road Food Street",
     ["Fort Road Food Street Lahore Pakistan"], ["fort road food street", "food street lahore"]),
    ("fasting-buddha", "Lahore Museum", "Artefacts", "Fasting Buddha",
     ["Fasting Buddha Lahore Museum Pakistan"], ["fasting buddha"]),
    ("old-lahore", "", "Archival Photographs", "Lahore in an old photograph",
     ["historic Lahore old photograph", "Lahore 19th century photograph"],
     ["lahore", "historic", "old", "189"]),
]


def request_bytes(url: str, attempts: int = 5) -> bytes:
    """GET with a descriptive User-Agent; backs off politely on 429/5xx."""
    last_error = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json,image/jpeg,image/*;q=0.9,*/*;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code} {exc.reason}"
            if exc.code not in (429, 500, 502, 503, 504):
                break                                    # 403/404 etc. will not fix themselves
            wait = exc.headers.get("Retry-After", "")
            time.sleep(int(wait) if wait.isdigit() else 3 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Network request failed for {url[:90]}...: {last_error}")


def clean(value: str) -> str:
    value = re.sub(r"<[^>]*>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def metadata_value(metadata: dict, key: str) -> str:
    item = metadata.get(key, {})
    if isinstance(item, dict):
        return clean(str(item.get("value", "")))
    return clean(str(item))


def reusable_licence(metadata: dict) -> str | None:
    """Accept common attribution licences; reject NC/ND and unknown terms."""
    licence = metadata_value(metadata, "LicenseShortName")
    terms = metadata_value(metadata, "UsageTerms")
    combined = f"{licence} {terms}".lower().replace("creative commons", "cc")
    compact = re.sub(r"\s+", " ", combined)
    if ("noncommercial" in compact or "non-commercial" in compact or "no derivatives" in compact
            or re.search(r"\bcc[\s-]*by[\s-]*(sa[\s-]*)?(nc|nd)\b", compact)
            or re.search(r"-n[cd]\b", compact)):
        return None                 # e.g. "CC BY-NC 4.0", "CC BY-ND 2.0", "CC BY-NC-SA 3.0"
    if re.search(r"\bcc\s*by\s*-?\s*sa\b", compact) or "cc-by-sa" in compact:
        return licence or terms or "CC BY-SA (verify on source page)"
    if re.search(r"\bcc\s*by\b", compact) or "cc-by" in compact:
        return licence or terms or "CC BY (verify on source page)"
    if "cc0" in compact or "public domain" in compact or "public-domain" in compact:
        return licence or terms or "Public domain"
    return None


def search_commons(query: str) -> list[dict]:
    params = {
        "action": "query",
        "format": "json",
        "formatversion": "2",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": query + " filetype:bitmap",
        "gsrlimit": "50",
        "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata",
        "iiurlwidth": str(THUMB_WIDTH),
    }
    url = API + "?" + urllib.parse.urlencode(params)
    payload = json.loads(request_bytes(url).decode("utf-8"))
    pages = payload.get("query", {}).get("pages", [])
    return pages if isinstance(pages, list) else list(pages.values())


def find_photo(queries: list[str], preferred_phrases: list[str]):
    seen = set()
    candidates = []
    for query in queries:
        for page in search_commons(query):
            title = page.get("title", "")
            if title in seen:
                continue
            seen.add(title)
            infos = page.get("imageinfo", [])
            if not infos:
                continue
            info = infos[0]
            if info.get("mime") != "image/jpeg":
                continue
            metadata = info.get("extmetadata", {})
            licence = reusable_licence(metadata)
            if not licence:
                continue
            title_lower = title.lower()
            # Prefer exact subject titles, but retain other search matches as fallbacks.
            score = sum(4 for phrase in preferred_phrases if phrase in title_lower)
            score += 1 if "lahore" in title_lower else 0
            candidates.append((score, page.get("index", 9999), info, metadata, licence, title))
        time.sleep(0.4)
    if not candidates:
        return None
    candidates.sort(key=lambda row: (-row[0], row[1], row[5].lower()))
    return candidates[0][2:]


def is_jpeg(data: bytes) -> bool:
    return len(data) > 10_000 and data[:3] == b"\xff\xd8\xff"


def load_credits(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("credits.json must contain a JSON list")
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError(f"Could not read {path}: {exc}. Please back it up and fix/remove the invalid file.")


def main() -> int:
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    credits_path = PHOTO_DIR / "credits.json"
    credits = load_credits(credits_path)
    successful = 0
    failed = []

    print("LHR Heritage | Wikimedia Commons photo downloader")
    print(f"Destination: {PHOTO_DIR}\n")

    for stem, place, section, title, queries, preferred in WANTED:
        filename = stem + ".jpg"
        target = PHOTO_DIR / filename
        existing_credit = next((item for item in credits if item.get("filename") == filename), None)

        if target.exists() and existing_credit:
            print(f"[SKIP] {title}: file and credits already exist")
            continue
        if target.exists() and not existing_credit:
            print(f"[KEEP] {filename} already exists without credits.json entry; not overwriting your file.")
            print("       Add it through Manage archive > Images > Add new, or back it up before retrying.\n")
            continue

        try:
            print(f"[SEARCH] {title} ...")
            found = find_photo(queries, preferred)
            if not found:
                failed.append(title)
                print("  [NOT FOUND] No suitable JPEG with an accepted free licence was found.\n")
                continue

            info, metadata, licence, commons_title = found
            image_data = b""
            for image_url in (info.get("thumburl"), info.get("url")):   # thumbnail first, original as fallback
                if not image_url:
                    continue
                try:
                    image_data = request_bytes(image_url)
                    break
                except RuntimeError as exc:
                    print(f"  [retry] {exc}")
            if not image_data:
                raise RuntimeError("Commons did not provide a downloadable image URL")
            if not is_jpeg(image_data):
                raise RuntimeError("The returned file was not a valid JPEG image")

            temp = target.with_suffix(".jpg.part")
            temp.write_bytes(image_data)
            temp.replace(target)

            credit = {
                "filename": filename,
                "place": place,
                "gallery_section": section,
                "title": title,
                "description": metadata_value(metadata, "ImageDescription")[:600],
                "source_url": info.get("descriptionurl", ""),
                "author": metadata_value(metadata, "Artist")[:200] or "Author not stated on Commons page",
                "licence": licence,
            }
            credits = [item for item in credits if item.get("filename") != filename]
            credits.append(credit)
            credits_path.write_text(json.dumps(credits, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            successful += 1
            print(f"  [SAVED] {filename} | {licence}")
            print(f"          Commons file: {commons_title}")
            time.sleep(1)
        except Exception as exc:
            failed.append(title)
            print(f"  [ERROR] {exc}\n")

    print("\nFinished.")
    print(f"New photographs downloaded: {successful}")
    print(f"Credits file: {credits_path}")
    if failed:
        print("Not downloaded (try again later or add manually):")
        for title in failed:
            print(" - " + title)
    print("\nIMPORTANT: Check every photograph visually before using it in your archive.")
    print("Then close and reopen the LHR Heritage app so its database imports credits.json.")
    return 0 if successful or not failed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nCancelled by user.")
        raise SystemExit(130)
    except Exception as error:
        print(f"\nFATAL: {error}", file=sys.stderr)
        raise SystemExit(1)
