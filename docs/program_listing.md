# Листинг программы

Ниже приведён актуальный листинг основных исходных файлов проекта.

## app.py

```python
import streamlit as st
import streamlit.components.v1 as components
from src.data_loader import load_and_clean_data
from src.recommender import ContentRecommender
from src.survey_logic import QUESTIONS
import os
import html
import json
import re
from urllib.parse import quote_plus
from urllib.parse import urlencode
from urllib.parse import quote
from urllib.request import urlopen
from urllib.request import Request
from urllib.error import URLError, HTTPError
# st.cache_resource.clear()

# 1. Настройка страницы и кастомный CSS
st.set_page_config(page_title="ИИ-рекомендации 2026", page_icon="🎯", layout="wide")

st.markdown("""
    <style>
    :root {
        --bg: #101418;
        --panel: #171d24;
        --panel-soft: #1f2730;
        --text: #f8fafc;
        --muted: #a8b3c2;
        --line: rgba(255,255,255,0.10);
        --teal: #1fb6a6;
        --coral: #ff6b57;
        --amber: #f7b955;
        --app-bg:
            radial-gradient(circle at 15% 10%, rgba(31,182,166,0.16), transparent 28%),
            radial-gradient(circle at 85% 0%, rgba(255,107,87,0.12), transparent 26%),
            linear-gradient(135deg, #0f1318 0%, #151b22 48%, #101418 100%);
        --header-bg: rgba(16,20,24,0.82);
        --sidebar-bg: linear-gradient(180deg, rgba(23,29,36,0.98), rgba(16,20,24,0.98));
        --select-bg: #222b35;
        --hero-bg: linear-gradient(135deg, rgba(31,182,166,0.18), rgba(255,107,87,0.12));
        --card-bg: linear-gradient(180deg, rgba(31,39,48,0.96), rgba(23,29,36,0.96));
        --cover-bg: #0f1318;
        --shadow: rgba(0,0,0,0.24);
        --hero-shadow: rgba(0,0,0,0.28);
        --menu-text: #ffffff;
        --rating-text: #9ff5eb;
        --match-text: #ffd98a;
        --user-font: Inter, "Segoe UI", Arial, sans-serif;
        --text-scale: 1;
    }

    html[data-app-theme="light"] {
        --bg: #f5f7fb;
        --panel: #ffffff;
        --panel-soft: #eef3f7;
        --text: #111827;
        --muted: #536070;
        --line: rgba(15,23,42,0.14);
        --app-bg:
            radial-gradient(circle at 12% 8%, rgba(31,182,166,0.14), transparent 30%),
            radial-gradient(circle at 88% 0%, rgba(255,107,87,0.12), transparent 28%),
            linear-gradient(135deg, #f7fbfc 0%, #eef4f7 52%, #fff7f3 100%);
        --header-bg: rgba(255,255,255,0.84);
        --sidebar-bg: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(239,246,248,0.98));
        --select-bg: #ffffff;
        --hero-bg: linear-gradient(135deg, rgba(31,182,166,0.13), rgba(255,107,87,0.10));
        --card-bg: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(246,250,251,0.98));
        --cover-bg: #f1f5f9;
        --shadow: rgba(15,23,42,0.12);
        --hero-shadow: rgba(15,23,42,0.12);
        --menu-text: #111827;
        --rating-text: #0f766e;
        --match-text: #8a5a00;
    }

    .stApp {
        background: var(--app-bg);
        color: var(--text);
        font-family: var(--user-font);
        font-size: calc(1rem * var(--text-scale));
    }
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6,
    .stApp p,
    .stApp label,
    .stApp button,
    .stApp input,
    .stApp textarea,
    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stText"],
    .stApp .result-card,
    .stApp .external-link {
        font-family: var(--user-font) !important;
    }
    header[data-testid="stHeader"] {
        background: var(--header-bg);
        backdrop-filter: blur(12px);
    }
    [data-testid="stToolbar"] {
        visibility: visible !important;
    }
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
    }
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    [data-testid="stElementToolbar"] {
        display: none !important;
    }

    /* Russian labels for Streamlit's built-in menu. */
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"],
    div[data-baseweb="popover"] [role="menu"] label {
        color: transparent !important;
        position: relative;
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"] *,
    div[data-baseweb="popover"] [role="menu"] label * {
        color: transparent !important;
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]::after,
    div[data-baseweb="popover"] [role="menu"] label::after {
        color: var(--menu-text) !important;
        left: 0;
        position: absolute;
        top: 50%;
        transform: translateY(-50%);
        white-space: nowrap;
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]:nth-of-type(1)::after {
        content: "Перезапустить";
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]:nth-of-type(2)::after {
        content: "Автозапуск";
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]:nth-of-type(3)::after {
        content: "Очистить кэш";
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]:nth-of-type(4)::after {
        content: "Печать";
    }
    div[data-baseweb="popover"] [role="menu"] [role="menuitem"]:nth-of-type(5)::after {
        content: "Запись экрана";
    }
    div[data-baseweb="popover"] [role="radiogroup"] label,
    div[data-baseweb="popover"] [role="radiogroup"] label * {
        color: inherit !important;
        position: static;
    }
    .main .block-container {
        max-width: 1180px;
        padding-top: 2.2rem;
        padding-bottom: 4rem;
    }
    [data-testid="stSidebar"] {
        background: var(--sidebar-bg);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] label {
        color: var(--text);
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: var(--muted);
    }
    .stSelectbox [data-baseweb="select"] > div {
        background: var(--select-bg);
        border: 1px solid var(--line);
        border-radius: 8px;
        color: var(--text);
    }
    .app-hero {
        background: var(--hero-bg);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 28px 30px;
        margin-bottom: 22px;
        box-shadow: 0 18px 45px var(--hero-shadow);
    }
    .app-hero h1 {
        margin: 0 0 8px 0;
        color: var(--text);
        font-size: calc(2.2rem * var(--text-scale));
        line-height: 1.1;
        letter-spacing: 0;
    }
    .app-hero p {
        margin: 0;
        color: var(--muted);
        font-size: calc(1.02rem * var(--text-scale));
        max-width: 760px;
    }
    .section-title {
        color: var(--text);
        margin: 24px 0 12px 0;
        font-size: calc(1.35rem * var(--text-scale));
        font-weight: 800;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        min-height: 3.4em;
        background: linear-gradient(135deg, #1fb6a6, #ff6b57);
        color: white;
        font-weight: 800;
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 10px 25px rgba(0,0,0,0.22);
        transition: transform 0.15s ease, box-shadow 0.15s ease, filter 0.15s ease;
    }
    .stButton>button:hover {
        border: 1px solid rgba(255,255,255,0.25);
        filter: brightness(1.06);
        transform: translateY(-1px);
        box-shadow: 0 14px 32px rgba(0,0,0,0.28);
    }
    .stButton>button:active {
        transform: translateY(0);
    }
    .result-card {
        background: var(--card-bg);
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 14px;
        border: 1px solid var(--line);
        border-left: 5px solid var(--teal);
        box-shadow: 0 10px 28px var(--shadow);
        transition: border-color 0.15s ease, transform 0.15s ease;
    }
    .result-card:hover {
        border-color: rgba(31,182,166,0.46);
        transform: translateY(-1px);
    }
    .result-content {
        align-items: center;
        display: flex;
        gap: 18px;
        justify-content: space-between;
    }
    .result-main {
        align-items: center;
        display: flex;
        flex: 1;
        gap: 18px;
        min-width: 0;
    }
    .cover-wrap {
        background: var(--cover-bg);
        border: 1px solid var(--line);
        border-radius: 8px;
        flex: 0 0 92px;
        height: 130px;
        overflow: hidden;
        position: relative;
        width: 92px;
    }
    .cover-wrap.music-cover {
        height: 130px;
    }
    .cover-image {
        display: block;
        height: 100%;
        object-fit: contain;
        position: absolute;
        inset: 0;
        width: 100%;
    }
    .cover-image.fallback-image {
        z-index: 1;
    }
    .cover-image.remote-image {
        background: var(--cover-bg);
        z-index: 2;
    }
    .remote-cover-layer {
        background-color: var(--cover-bg);
        background-position: center;
        background-repeat: no-repeat;
        background-size: contain;
        height: 100%;
        position: absolute;
        inset: 0;
        width: 100%;
        z-index: 2;
    }
    .book-cover .remote-cover-layer,
    .movie-cover .remote-cover-layer {
        background-position: center top;
        background-size: cover;
    }
    .cover-fallback {
        align-items: center;
        color: rgba(255,255,255,0.88);
        display: flex;
        font-size: 0.78rem;
        font-weight: 800;
        height: 100%;
        justify-content: center;
        line-height: 1.2;
        padding: 10px;
        position: absolute;
        inset: 0;
        text-align: center;
        width: 100%;
        z-index: 1;
    }
    .result-text {
        min-width: 0;
    }
    .result-title {
        margin: 0;
        color: var(--text);
        font-size: calc(1.2rem * var(--text-scale));
        line-height: 1.25;
        letter-spacing: 0;
    }
    .result-info {
        color: var(--muted);
        margin: 7px 0 0 0;
        font-size: calc(0.94rem * var(--text-scale));
    }
    .match-badge {
        background: rgba(247,185,85,0.16);
        color: var(--match-text);
        border: 1px solid rgba(247,185,85,0.35);
        padding: 6px 10px;
        border-radius: 999px;
        font-size: calc(0.84em * var(--text-scale));
        font-weight: 800;
        white-space: nowrap;
    }
    .rating-stack {
        align-items: flex-end;
        display: flex;
        flex-direction: column;
        gap: 8px;
        margin-left: 20px;
    }
    .rating-badge {
        background: rgba(31,182,166,0.16);
        border: 1px solid rgba(31,182,166,0.38);
        border-radius: 999px;
        color: var(--rating-text);
        font-size: calc(0.84em * var(--text-scale));
        font-weight: 800;
        padding: 6px 10px;
        white-space: nowrap;
    }
    .external-link,
    .external-link:visited {
        display: inline-block;
        margin-top: 12px;
        color: #ffffff !important;
        background: rgba(31,182,166,0.92);
        padding: 8px 13px;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 800;
        font-size: calc(0.9em * var(--text-scale));
        border: 1px solid rgba(255,255,255,0.12);
    }
    .external-links {
        align-items: center;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 12px;
    }
    .external-links .external-link {
        margin-top: 0;
    }
    .external-link:hover {
        background: #ff6b57;
        color: #ffffff !important;
        text-decoration: none;
    }
    hr {
        border-color: var(--line);
    }
    @media (max-width: 760px) {
        .app-hero {
            padding: 22px 20px;
        }
        .app-hero h1 {
            font-size: 1.65rem;
        }
        .result-card > div {
            align-items: flex-start !important;
            gap: 14px;
        }
        .result-content,
        .result-main {
            align-items: flex-start;
        }
        .result-main {
            gap: 12px;
        }
        .cover-wrap {
            flex-basis: 72px;
            height: 104px;
            width: 72px;
        }
        .cover-wrap.music-cover {
            height: 104px;
        }
        .match-badge {
            display: inline-block;
            margin-top: 4px;
        }
        .rating-stack {
            align-items: flex-start;
            margin-left: 0;
        }
    }
    </style>
    """, unsafe_allow_html=True)

TRANSLATION_CACHE_PATH = "models/translation_cache.json"
IMAGE_CACHE_PATH = "models/image_cache.json"
OMDB_API_KEY = os.environ.get("OMDB_API_KEY", "thewdb")
CYRILLIC_RE = re.compile(r"[а-яА-ЯёЁ]")

CONTENT_LABELS = {
    "movie": "Фильмы",
    "book": "Книги",
    "music": "Музыка",
}

LINK_LABELS = {
    "movie": "Смотреть бесплатно",
    "book": "Найти книгу",
    "music": "Найти трек",
}

FALLBACK_WORDS = {
    "Action": "Боевик",
    "Adventure": "Приключения",
    "Animation": "Анимация",
    "Comedy": "Комедия",
    "Crime": "Криминал",
    "Documentary": "Документальный",
    "Drama": "Драма",
    "Family": "Семейный",
    "Fantasy": "Фэнтези",
    "History": "История",
    "Horror": "Ужасы",
    "Music": "Музыка",
    "Mystery": "Детектив",
    "Romance": "Романтика",
    "Science Fiction": "Научная фантастика",
    "Thriller": "Триллер",
    "War": "Военный",
    "Western": "Вестерн",
    "unknown": "неизвестно",
}


def load_translation_cache():
    if not os.path.exists(TRANSLATION_CACHE_PATH):
        return {}
    try:
        with open(TRANSLATION_CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


def save_translation_cache(cache):
    os.makedirs(os.path.dirname(TRANSLATION_CACHE_PATH), exist_ok=True)
    try:
        with open(TRANSLATION_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


TRANSLATION_CACHE = load_translation_cache()


def load_image_cache():
    if not os.path.exists(IMAGE_CACHE_PATH):
        return {}
    try:
        with open(IMAGE_CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


def save_image_cache(cache):
    os.makedirs(os.path.dirname(IMAGE_CACHE_PATH), exist_ok=True)
    try:
        with open(IMAGE_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


IMAGE_CACHE = load_image_cache()


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=4) as response:
        return json.loads(response.read().decode("utf-8"))


def upscale_itunes_artwork(url):
    return re.sub(r"/\d+x\d+bb\.", "/600x600bb.", url)


def upscale_wikipedia_thumbnail(url):
    return re.sub(r"/\d+px-", "/500px-", url)


def get_wikipedia_summary_image(page_title):
    summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(page_title, safe='')}"
    payload = fetch_json(summary_url)
    thumbnail = payload.get("thumbnail", {}).get("source", "")
    if thumbnail:
        return upscale_wikipedia_thumbnail(thumbnail)
    return payload.get("originalimage", {}).get("source", "")


def get_wikipedia_movie_poster(title):
    clean_title = re.sub(r"\([^)]*\)", "", str(title)).strip()
    if not clean_title:
        return ""

    cache_key = f"wikipedia:movie:{clean_title}"
    cached_image = IMAGE_CACHE.get(cache_key)
    if cached_image:
        return cached_image

    image_url = ""
    search_terms = [f"{clean_title} film", clean_title]
    try:
        for search_term in search_terms:
            params = urlencode({
                "action": "opensearch",
                "search": search_term,
                "limit": 5,
                "namespace": 0,
                "format": "json",
            })
            payload = fetch_json(f"https://en.wikipedia.org/w/api.php?{params}")
            page_titles = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
            if not page_titles:
                continue

            preferred_titles = sorted(
                page_titles,
                key=lambda value: 0 if "film" in str(value).lower() else 1,
            )
            for page_title in preferred_titles:
                image_url = get_wikipedia_summary_image(page_title)
                if image_url:
                    IMAGE_CACHE[cache_key] = image_url
                    save_image_cache(IMAGE_CACHE)
                    return image_url
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        image_url = ""

    IMAGE_CACHE[cache_key] = image_url
    save_image_cache(IMAGE_CACHE)
    return image_url


def get_omdb_movie_poster(title):
    clean_title = re.sub(r"\([^)]*\)", "", str(title)).strip()
    if not clean_title:
        return ""

    cache_key = f"omdb:movie:{clean_title}"
    cached_image = IMAGE_CACHE.get(cache_key)
    if cached_image:
        return cached_image

    image_url = ""
    try:
        params = urlencode({"t": clean_title, "type": "movie", "apikey": OMDB_API_KEY})
        payload = fetch_json(f"https://www.omdbapi.com/?{params}")
        poster = str(payload.get("Poster", "")).strip()
        if payload.get("Response") == "True" and poster and poster.upper() != "N/A":
            image_url = poster
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        image_url = ""

    IMAGE_CACHE[cache_key] = image_url
    save_image_cache(IMAGE_CACHE)
    return image_url


def get_itunes_artwork(query, media, entity=None, limit=5):
    entity_name = entity or "default"
    cache_key = f"itunes:{media}:{entity_name}:{limit}:{query}"
    cached_image = IMAGE_CACHE.get(cache_key)
    if cached_image:
        return cached_image

    params_data = {"term": query, "media": media, "limit": limit, "country": "US"}
    if media == "movie":
        params_data["entity"] = "movie"
    elif entity:
        params_data["entity"] = entity
    params = urlencode(params_data)
    image_url = ""
    try:
        payload = fetch_json(f"https://itunes.apple.com/search?{params}")
        results = payload.get("results", [])
        for result in results:
            image_url = (
                result.get("artworkUrl100")
                or result.get("artworkUrl60")
                or result.get("artworkUrl30")
                or ""
            )
            if image_url:
                image_url = upscale_itunes_artwork(image_url)
                break
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        image_url = ""

    IMAGE_CACHE[cache_key] = image_url
    save_image_cache(IMAGE_CACHE)
    return image_url


def get_music_cover(title, artist="", album=""):
    title = str(title).strip()
    artist = str(artist).strip()
    album = str(album).strip()

    queries = []
    if album and artist and album.lower() not in {"unknown", "nan"} and artist.lower() not in {"unknown", "nan"}:
        queries.append((f"{album} {artist}", "album"))
    if title and artist and title.lower() not in {"unknown", "nan"} and artist.lower() not in {"unknown", "nan"}:
        queries.append((f"{title} {artist}", "song"))
    if album and title and album.lower() not in {"unknown", "nan"} and title.lower() not in {"unknown", "nan"}:
        queries.append((f"{album} {title}", "album"))
    if album and album.lower() not in {"unknown", "nan"}:
        queries.append((album, "album"))
    if title and title.lower() not in {"unknown", "nan"}:
        queries.append((title, "song"))

    seen = set()
    for query, entity in queries:
        normalized_query = query.lower().strip()
        cache_key = (normalized_query, entity)
        if not normalized_query or cache_key in seen:
            continue
        seen.add(cache_key)
        image_url = get_itunes_artwork(query, "music", entity=entity, limit=5)
        if image_url:
            return image_url

    return ""


def normalize_isbn(value):
    raw_value = str(value).strip()
    raw_value = re.sub(r"\.0$", "", raw_value)
    cleaned = re.sub(r"[^0-9Xx]", "", raw_value)
    if cleaned.lower() in {"", "nan", "unknown"}:
        return ""
    if len(cleaned) == 14 and cleaned.startswith(("978", "979")) and cleaned.endswith("0"):
        cleaned = cleaned[:-1]
    if len(cleaned) == 13 and cleaned.startswith(("978", "979")):
        return cleaned
    if len(cleaned) == 10:
        return cleaned
    return ""


def normalize_google_books_image(url):
    if not url:
        return ""
    normalized = str(url).replace("http://", "https://")
    normalized = re.sub(r"&zoom=\d+", "&zoom=0", normalized)
    if "zoom=" not in normalized:
        separator = "&" if "?" in normalized else "?"
        normalized = f"{normalized}{separator}zoom=0"
    return normalized


def get_google_books_cover(title, author="", isbn=""):
    query_parts = []
    if isbn:
        query_parts.append(f"isbn:{isbn}")
    else:
        if title:
            query_parts.append(f'intitle:"{title}"')
        if author and author.lower() not in {"unknown", "nan"}:
            query_parts.append(f'inauthor:"{author}"')

    query = " ".join(query_parts).strip()
    if not query:
        return ""

    cache_key = f"googlebooks:{query}"
    cached_image = IMAGE_CACHE.get(cache_key)
    if cached_image:
        return cached_image

    image_url = ""
    try:
        params = urlencode({
            "q": query,
            "maxResults": 3,
            "printType": "books",
        })
        payload = fetch_json(f"https://www.googleapis.com/books/v1/volumes?{params}")
        for item in payload.get("items", []):
            image_links = item.get("volumeInfo", {}).get("imageLinks", {})
            image_url = (
                image_links.get("extraLarge")
                or image_links.get("large")
                or image_links.get("medium")
                or image_links.get("small")
                or image_links.get("thumbnail")
                or image_links.get("smallThumbnail")
                or ""
            )
            image_url = normalize_google_books_image(image_url)
            if image_url:
                break
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        image_url = ""

    IMAGE_CACHE[cache_key] = image_url
    save_image_cache(IMAGE_CACHE)
    return image_url


def get_openlibrary_cover(isbn):
    if not isbn:
        return ""
    return f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg?default=false"


def get_openlibrary_search_cover(title, author="", isbn=""):
    query_label = isbn or f"{title} {author}".strip()
    if not query_label:
        return ""

    cache_key = f"openlibrary-search:{query_label}"
    cached_image = IMAGE_CACHE.get(cache_key)
    if cached_image:
        return cached_image

    image_url = ""
    try:
        if isbn:
            params = urlencode({"isbn": isbn, "limit": 1})
        else:
            params_data = {"title": title, "limit": 3}
            if author and author.lower() not in {"unknown", "nan"}:
                params_data["author"] = author
            params = urlencode(params_data)

        payload = fetch_json(f"https://openlibrary.org/search.json?{params}")
        for item in payload.get("docs", []):
            cover_id = item.get("cover_i")
            if cover_id:
                image_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
                break
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        image_url = ""

    IMAGE_CACHE[cache_key] = image_url
    save_image_cache(IMAGE_CACHE)
    return image_url


def get_book_cover(title, author, isbn13="", isbn=""):
    isbn_candidates = []
    for candidate in (isbn13, isbn):
        if candidate and candidate not in isbn_candidates:
            isbn_candidates.append(candidate)

    for book_id in isbn_candidates:
        image_url = get_openlibrary_search_cover(title, author, book_id)
        if image_url:
            return image_url

    image_url = get_openlibrary_search_cover(title, author)
    if image_url:
        return image_url

    for book_id in isbn_candidates:
        image_url = get_google_books_cover(title, author, book_id)
        if image_url:
            return image_url

    image_url = get_google_books_cover(title, author)
    if image_url:
        return image_url

    for book_id in isbn_candidates:
        image_url = get_openlibrary_cover(book_id)
        if image_url:
            return image_url

    return ""


def get_cover_url(content_type, row):
    title = str(row.get("title", "")).strip()
    info = str(row.get("info", "")).strip()

    if content_type == "movie":
        clean_title = re.sub(r"\([^)]*\)", "", title).strip()
        movie_title = clean_title or title
        return (
            get_omdb_movie_poster(movie_title)
            or get_wikipedia_movie_poster(movie_title)
            or get_itunes_artwork(movie_title, "movie")
        )

    if content_type == "music":
        album = str(row.get("album", "")).strip()
        return get_music_cover(title, info, album)

    if content_type == "book":
        isbn13 = normalize_isbn(row.get("isbn13", ""))
        isbn = normalize_isbn(row.get("isbn", ""))
        return get_book_cover(title, info, isbn13, isbn)

    return ""


def wrap_cover_title(text, max_line_length=14, max_lines=4):
    words = re.split(r"\s+", str(text).strip())
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_line_length:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word[:max_line_length]
        if len(lines) == max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    return lines or ["Постер"]


def build_fallback_cover_src(content_type, title):
    labels = {
        "movie": "ФИЛЬМ",
        "music": "АЛЬБОМ",
        "book": "КНИГА",
    }
    sizes = {
        "music": ("320", "320", "160"),
    }
    width, height, center_x = sizes.get(content_type, ("320", "460", "160"))
    label = labels.get(content_type, "ОБЛОЖКА")
    title_lines = wrap_cover_title(title)
    title_svg = []
    start_y = int(height) // 2 - (len(title_lines) * 18)
    for index, line in enumerate(title_lines):
        title_svg.append(
            f'<text x="{center_x}" y="{start_y + index * 38}" text-anchor="middle" '
            f'font-family="Arial, sans-serif" font-size="30" font-weight="800" fill="#ffffff">{html.escape(line)}</text>'
        )

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#1fb6a6"/>
          <stop offset="55%" stop-color="#1f2730"/>
          <stop offset="100%" stop-color="#ff6b57"/>
        </linearGradient>
        <radialGradient id="shine" cx="20%" cy="15%" r="75%">
          <stop offset="0%" stop-color="rgba(255,255,255,0.34)"/>
          <stop offset="100%" stop-color="rgba(255,255,255,0)"/>
        </radialGradient>
      </defs>
      <rect width="100%" height="100%" rx="22" fill="url(#bg)"/>
      <rect width="100%" height="100%" rx="22" fill="url(#shine)"/>
      <text x="{center_x}" y="52" text-anchor="middle" font-family="Arial, sans-serif" font-size="22" font-weight="800" fill="#ffd98a">{label}</text>
      {''.join(title_svg)}
      <text x="{center_x}" y="{int(height) - 34}" text-anchor="middle" font-family="Arial, sans-serif" font-size="18" font-weight="700" fill="rgba(255,255,255,0.78)">AI Recommender</text>
    </svg>
    """
    return "data:image/svg+xml;charset=utf-8," + quote(" ".join(svg.split()))


def build_cover_html(content_type, image_url, title):
    cover_class = f"cover-wrap {content_type}-cover"
    safe_image_url = html.escape(str(image_url), quote=True)
    fallback_label = {
        "movie": "Постер",
        "music": "Обложка альбома",
        "book": "Обложка книги",
    }.get(content_type, "Обложка")
    safe_fallback_src = html.escape(build_fallback_cover_src(content_type, title), quote=True)

    if safe_image_url:
        return (
            f'<div class="{cover_class}">'
            f'<img class="cover-image fallback-image" src="{safe_fallback_src}" alt="{fallback_label}" loading="lazy">'
            f'<div class="remote-cover-layer" style="background-image:url(&quot;{safe_image_url}&quot;);"></div>'
            "</div>"
        )

    return (
        f'<div class="{cover_class}">'
        f'<img class="cover-image fallback-image" src="{safe_fallback_src}" alt="{fallback_label}" loading="lazy">'
        "</div>"
    )


def fallback_translate(text):
    translated = str(text)
    for source, target in FALLBACK_WORDS.items():
        translated = re.sub(rf"\b{re.escape(source)}\b", target, translated, flags=re.IGNORECASE)
    return translated


def translate_to_russian(text):
    text = str(text).strip()
    if not text or CYRILLIC_RE.search(text):
        return text

    cache_key = text[:450]
    if cache_key in TRANSLATION_CACHE:
        return TRANSLATION_CACHE[cache_key]

    translated = fallback_translate(text)
    try:
        params = urlencode({"q": cache_key, "langpair": "en|ru"})
        with urlopen(f"https://api.mymemory.translated.net/get?{params}", timeout=4) as response:
            payload = json.loads(response.read().decode("utf-8"))
        candidate = payload.get("responseData", {}).get("translatedText", "").strip()
        if candidate:
            translated = html.unescape(candidate)
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError, OSError):
        pass

    TRANSLATION_CACHE[cache_key] = translated
    save_translation_cache(TRANSLATION_CACHE)
    return translated


def build_external_link(content_type, title, info):
    query = quote_plus(f"{title} {info}")
    if content_type == "movie":
        free_movie_query = quote_plus(f"{title} фильм полностью бесплатно официально")
        return LINK_LABELS["movie"], f"https://www.youtube.com/results?search_query={free_movie_query}"
    if content_type == "music":
        return LINK_LABELS["music"], f"https://music.youtube.com/search?q={query}"
    if content_type == "book":
        return LINK_LABELS["book"], f"https://www.goodreads.com/search?q={query}"
    return "Открыть ссылку", f"https://www.google.com/search?q={query}"

def build_external_links(content_type, title, info):
    title_query = quote_plus(str(title))

    if content_type == "movie":
        free_query = quote_plus(f"{title} фильм полностью бесплатно официально")
        return [
            ("YouTube", f"https://www.youtube.com/results?search_query={free_query}"),
            ("Rutube", f"https://rutube.ru/search/?query={free_query}"),
            ("VK Видео", f"https://vk.com/video?q={free_query}"),
            ("Где доступен", f"https://www.justwatch.com/ru/search?q={title_query}"),
        ]

    if content_type == "book":
        book_query = quote_plus(f"{title} {info}")
        free_book_query = quote_plus(f"{title} {info} читать бесплатно")
        return [
            ("Open Library", f"https://openlibrary.org/search?q={book_query}"),
            ("Internet Archive", f"https://archive.org/search?query={book_query}&and%5B%5D=mediatype%3A%22texts%22"),
            ("Google Books", f"https://books.google.com/books?q={book_query}"),
            ("Поиск", f"https://www.google.com/search?q={free_book_query}"),
        ]

    if content_type == "music":
        music_query = quote_plus(f"{title} {info}")
        return [
            ("YouTube Music", f"https://music.youtube.com/search?q={music_query}"),
            ("Spotify", f"https://open.spotify.com/search/{music_query}"),
            ("SoundCloud", f"https://soundcloud.com/search?q={music_query}"),
        ]

    return [build_external_link(content_type, title, info)]


def build_rating_label(content_type, row, score_display):
    rating_label = str(row.get("rating_label", "")).strip()
    rating_value = row.get("rating", 0)

    if content_type == "movie" and rating_label == "по совпадению":
        return f"Рейтинг: {score_display}/100"

    if rating_label and rating_label.lower() not in {"nan", "unknown", "0/10", "0.0/10"}:
        prefix = {
            "movie": "Рейтинг",
            "music": "Популярность",
            "book": "Оценка",
        }.get(content_type, "Рейтинг")
        return f"{prefix}: {rating_label}"

    try:
        numeric_rating = float(rating_value)
    except (TypeError, ValueError):
        numeric_rating = 0

    if numeric_rating > 0:
        if content_type == "music":
            return f"Популярность: {numeric_rating:.0f}/100"
        if content_type == "book":
            return f"Оценка: {numeric_rating:.1f}/5"
        return f"Рейтинг: {numeric_rating:.1f}/10"

    return f"Рейтинг: {score_display}/100"


def init_favorites_state():
    if "favorites" not in st.session_state:
        st.session_state.favorites = {}
    if "selected_favorite_id" not in st.session_state:
        st.session_state.selected_favorite_id = None


def make_favorite_id(content_type, item):
    title = str(item.get("title", "")).strip().lower()
    info = str(item.get("info", "")).strip().lower()
    isbn13 = str(item.get("isbn13", "")).strip().lower()
    isbn = str(item.get("isbn", "")).strip().lower()
    album = str(item.get("album", "")).strip().lower()
    return "||".join([content_type, title, info, isbn13, isbn, album])


def build_favorite_item(content_type, row, score_display):
    item = {
        "type": content_type,
        "title": row.get("title", "Без названия"),
        "info": row.get("info", "Информация отсутствует"),
        "rating_label": row.get("rating_label", ""),
        "rating": row.get("rating", 0),
        "score_display": score_display,
        "album": row.get("album", ""),
        "isbn": row.get("isbn", ""),
        "isbn13": row.get("isbn13", ""),
        "cover_url": get_cover_url(content_type, row),
    }
    item["favorite_id"] = make_favorite_id(content_type, item)
    return item


def render_content_card(item, button_key_prefix):
    content_type = item["type"]
    title_text = item.get("title", "Без названия")
    info_text = item.get("info", "Информация отсутствует")
    score_display = int(item.get("score_display", 0))
    favorite_id = item["favorite_id"]
    is_saved = favorite_id in st.session_state.favorites

    external_links = build_external_links(content_type, title_text, info_text)
    translated_title = translate_to_russian(title_text)
    translated_info = translate_to_russian(info_text)
    safe_title = html.escape(str(translated_title))
    safe_info = html.escape(str(translated_info))
    external_links_html = "".join(
        f'<a class="external-link" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>'
        for label, url in external_links
    )
    cover_html = build_cover_html(content_type, item.get("cover_url"), translated_title)
    rating_label = html.escape(build_rating_label(content_type, item, score_display))

    card_html = (
        '<div class="result-card">'
        '<div class="result-content">'
        '<div class="result-main">'
        f'{cover_html}'
        '<div class="result-text">'
        f'<h3 class="result-title">{safe_title}</h3>'
        f'<p class="result-info">Описание: {safe_info}</p>'
        f'<div class="external-links">{external_links_html}</div>'
        '</div>'
        '</div>'
        '<div class="rating-stack">'
        f'<span class="rating-badge">{rating_label}</span>'
        f'<span class="match-badge">{score_display}% совпадение</span>'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)

    action_cols = st.columns([1.3, 4.7])
    with action_cols[0]:
        if is_saved:
            if st.button("💔 Убрать", key=f"{button_key_prefix}_remove_{favorite_id}"):
                st.session_state.favorites.pop(favorite_id, None)
                if st.session_state.selected_favorite_id == favorite_id:
                    st.session_state.selected_favorite_id = None
                st.toast("Удалено из избранного")
                st.rerun()
        else:
            if st.button("❤️ В избранное", key=f"{button_key_prefix}_add_{favorite_id}"):
                st.session_state.favorites[favorite_id] = item
                st.session_state.selected_favorite_id = favorite_id
                st.toast("Добавлено в избранное")
                st.rerun()
    with action_cols[1]:
        if is_saved:
            st.caption("Сохранено в избранном")
        else:
            st.caption("Нажмите, чтобы быстро сохранить рекомендацию")


def render_favorite_platform_links(item):
    links = build_external_links(item["type"], item["title"], item.get("info", ""))
    links_html = "".join(
        f'<a class="external-link" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>'
        for label, url in links
    )
    st.markdown(f'<div class="external-links">{links_html}</div>', unsafe_allow_html=True)


def install_streamlit_russian_ui_patch():
    components.html(
        """
        <script>
        const translations = new Map([
          ["Deploy", "Опубликовать"],
          ["Deploy this app using...", "Опубликовать приложение через..."],
          ["Streamlit Community Cloud", "Streamlit Community Cloud"],
          ["For community, always free", "Для сообщества, всегда бесплатно"],
          ["For personal hobbies and learning", "Для личных проектов и обучения"],
          ["Deploy unlimited public apps", "Публикация неограниченного числа открытых приложений"],
          ["Explore and learn from Streamlit’s community and popular apps", "Изучайте примеры и популярные приложения сообщества Streamlit"],
          ["Snowflake", "Snowflake"],
          ["For enterprise", "Для организаций"],
          ["Enterprise-level security, support, and fully managed infrastructure", "Корпоративная безопасность, поддержка и полностью управляемая инфраструктура"],
          ["Deploy unlimited private apps with role-based sharing", "Публикация неограниченного числа приватных приложений с доступом по ролям"],
          ["Integrate with Snowflake’s full data stack", "Интеграция с полным стеком данных Snowflake"],
          ["Other platforms", "Другие платформы"],
          ["For custom deployment", "Для собственного размещения"],
          ["Deploy on your own hardware or cloud service", "Размещение на своем сервере или в облачном сервисе"],
          ["Set up and maintain your own authentication, resources, and costs", "Самостоятельная настройка авторизации, ресурсов и расходов"],
          ["Deploy now", "Опубликовать"],
          ["Start trial", "Начать пробный период"],
          ["Learn more", "Подробнее"],
          ["System", "Система"],
          ["Light", "Светлая"],
          ["Dark", "Тёмная"],
          ["Rerun", "Перезапустить"],
          ["Auto rerun", "Автозапуск"],
          ["Clear cache", "Очистить кэш"],
          ["Print", "Печать"],
          ["Record screen", "Запись экрана"]
        ]);

        function translateTextNodes(root) {
          const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
          const nodes = [];
          while (walker.nextNode()) nodes.push(walker.currentNode);
          for (const node of nodes) {
            const original = node.nodeValue.trim().replace(/\\s+/g, " ");
            if (translations.has(original)) {
              node.nodeValue = node.nodeValue.replace(node.nodeValue.trim(), translations.get(original));
            }
            node.nodeValue = node.nodeValue.replace(/меспас/gi, "Книги");
          }
        }

        function disableBrowserAutotranslate() {
          const doc = window.parent.document;
          doc.documentElement.lang = "ru";
          doc.documentElement.setAttribute("translate", "no");
          doc.body.setAttribute("translate", "no");
          doc.body.classList.add("notranslate");

          let googleMeta = doc.querySelector('meta[name="google"]');
          if (!googleMeta) {
            googleMeta = doc.createElement("meta");
            googleMeta.name = "google";
            doc.head.appendChild(googleMeta);
          }
          googleMeta.content = "notranslate";
        }

        function parseRgb(value) {
          const match = String(value || "").match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
          if (!match) return null;
          return [Number(match[1]), Number(match[2]), Number(match[3])];
        }

        function isLightColor(rgb) {
          if (!rgb) return false;
          const [r, g, b] = rgb;
          return ((r * 299 + g * 587 + b * 114) / 1000) > 160;
        }

        function syncAppTheme() {
          const doc = window.parent.document;
          const root = doc.documentElement;
          const preferredTheme = root.dataset.appThemePreference;
          if (preferredTheme === "light" || preferredTheme === "dark") {
            root.dataset.appTheme = preferredTheme;
            return;
          }
          const rootStyles = window.parent.getComputedStyle(root);
          const streamlitBg =
            rootStyles.getPropertyValue("--background-color") ||
            rootStyles.getPropertyValue("--bg-color") ||
            window.parent.getComputedStyle(doc.body).backgroundColor;
          root.dataset.appTheme = isLightColor(parseRgb(streamlitBg)) ? "light" : "dark";
        }

        const deployMessages = {
          "Опубликовать": "Для публикации нужен доступ к Streamlit Community Cloud. Если сайт не открывается, проверьте интернет/VPN. Для деплоя загрузите проект на GitHub, затем в Streamlit Cloud выберите репозиторий, ветку и файл app.py.",
          "Deploy now": "Для публикации нужен доступ к Streamlit Community Cloud. Если сайт не открывается, проверьте интернет/VPN. Для деплоя загрузите проект на GitHub, затем в Streamlit Cloud выберите репозиторий, ветку и файл app.py.",
          "Начать пробный период": "Snowflake открывается на внешнем сайте. Если страница не загружается, проверьте интернет/VPN. Для этого проекта Snowflake не обязателен.",
          "Start trial": "Snowflake открывается на внешнем сайте. Если страница не загружается, проверьте интернет/VPN. Для этого проекта Snowflake не обязателен.",
          "Подробнее": "Кратко: чтобы опубликовать проект, загрузите папку проекта на GitHub, создайте приложение в Streamlit Community Cloud и укажите главный файл app.py.",
          "Learn more": "Кратко: чтобы опубликовать проект, загрузите папку проекта на GitHub, создайте приложение в Streamlit Community Cloud и укажите главный файл app.py."
        };

        function showDeployMessage(message) {
          const doc = window.parent.document;
          let toast = doc.getElementById("deploy-help-toast");
          if (!toast) {
            toast = doc.createElement("div");
            toast.id = "deploy-help-toast";
            toast.innerHTML = `
              <button class="deploy-toast-close" type="button">×</button>
              <strong>Публикация проекта</strong>
              <p></p>
            `;
            const style = doc.createElement("style");
            style.textContent = `
              #deploy-help-toast {
                background: linear-gradient(180deg, #1f2730, #171d24);
                border: 1px solid rgba(255,255,255,0.12);
                border-left: 5px solid #1fb6a6;
                border-radius: 8px;
                bottom: 24px;
                box-shadow: 0 18px 45px rgba(0,0,0,0.42);
                color: #f8fafc;
                max-width: 420px;
                padding: 16px 48px 16px 18px;
                position: fixed;
                right: 24px;
                width: calc(100% - 48px);
                z-index: 999999;
              }
              #deploy-help-toast strong {
                color: #ffffff;
                display: block;
                font-size: 1rem;
                margin-bottom: 6px;
              }
              #deploy-help-toast p {
                color: #cbd5e1;
                font-size: 0.92rem;
                line-height: 1.45;
                margin: 0;
              }
              .deploy-toast-close {
                background: transparent;
                border: 0;
                color: #ffffff;
                cursor: pointer;
                font-size: 24px;
                line-height: 1;
                position: absolute;
                right: 14px;
                top: 12px;
              }
            `;
            doc.head.appendChild(style);
            doc.body.appendChild(toast);
            toast.querySelector(".deploy-toast-close").onclick = () => toast.remove();
          }
          toast.querySelector("p").textContent = message;
          window.clearTimeout(window.__deployToastTimer);
          window.__deployToastTimer = window.setTimeout(() => toast.remove(), 9000);
        }

        function patchDeployButtons(root) {
          const controls = root.querySelectorAll('button, a, [role="button"]');
          for (const control of controls) {
            const text = control.textContent.trim().replace(/\\s+/g, " ");
            if (!deployMessages[text]) continue;
            control.remove();
          }
        }

        function patchParent() {
          try {
            const oldToast = window.parent.document.getElementById("deploy-help-toast");
            if (oldToast) oldToast.remove();
            disableBrowserAutotranslate();
            syncAppTheme();
            translateTextNodes(window.parent.document.body);
          } catch (error) {}
        }

        patchParent();
        setInterval(patchParent, 500);
        </script>
        """,
        height=0,
        width=0,
    )


FONT_OPTIONS = {
    "Системный": 'Inter, "Segoe UI", Arial, sans-serif',
    "Arial": 'Arial, "Segoe UI", sans-serif',
    "Georgia": 'Georgia, "Times New Roman", serif',
    "Verdana": 'Verdana, Geneva, sans-serif',
    "Tahoma": 'Tahoma, Geneva, sans-serif',
}

THEME_OPTIONS = {
    "Система": "system",
    "Светлая": "light",
    "Темная": "dark",
}


def apply_interface_settings(theme_label, font_label, text_size):
    theme_value = THEME_OPTIONS.get(theme_label, "system")
    font_value = FONT_OPTIONS.get(font_label, FONT_OPTIONS["Системный"])
    text_scale = max(0.85, min(float(text_size) / 100, 1.25))

    st.markdown(
        f"""
        <style>
        :root {{
            --user-font: {font_value};
            --text-scale: {text_scale:.2f};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    components.html(
        f"""
        <script>
        const root = window.parent.document.documentElement;
        root.dataset.appThemePreference = "{theme_value}";
        if ("{theme_value}" === "light" || "{theme_value}" === "dark") {{
          root.dataset.appTheme = "{theme_value}";
        }}
        root.style.setProperty("--user-font", `{font_value}`);
        root.style.setProperty("--text-scale", "{text_scale:.2f}");
        </script>
        """,
        height=0,
        width=0,
    )


@st.cache_resource
def init_system(cache_version="book-covers-v2"):
    df = load_and_clean_data()
    recommender = ContentRecommender()
    if not os.path.exists('models/embeddings.pkl'):
        recommender.create_embeddings(df)
    return df, recommender

install_streamlit_russian_ui_patch()

df, rec_sys = init_system()
init_favorites_state()

st.markdown("""
    <section class="app-hero">
        <h1>ИИ-система рекомендаций</h1>
        <p>Персональный подбор фильмов, книг и музыки на русском языке по вашему настроению, темпу и интересам.</p>
    </section>
""", unsafe_allow_html=True)

# --- ВЕРХНЯЯ ПАНЕЛЬ ---

# --- САЙДБАР С ТЕСТОМ ---
with st.sidebar:
    with st.expander("⚙️ Настройки интерфейса", expanded=False):
        ui_theme = st.radio(
            "Тема",
            list(THEME_OPTIONS.keys()),
            horizontal=True,
            key="ui_theme",
        )
        ui_font = st.selectbox(
            "Шрифт",
            list(FONT_OPTIONS.keys()),
            key="ui_font",
        )
        ui_text_size = st.slider(
            "Размер текста",
            min_value=85,
            max_value=125,
            value=100,
            step=5,
            format="%d%%",
            key="ui_text_size",
        )

    st.header("🎯 Настройка профиля")
    st.markdown("Ответьте на вопросы, чтобы ИИ определил ваш текущий вектор интересов.")
    
    user_profile_tags = []
    for q in QUESTIONS:
        choice = st.selectbox(q["question"], list(q["options"].keys()))
        user_profile_tags.append(q["options"][choice])
    
    user_query = " ".join(user_profile_tags)
    st.success("✅ Профиль готов к анализу")
    favorites_count = len(st.session_state.favorites)
    with st.expander(f"❤️ Избранное ({favorites_count})", expanded=favorites_count > 0):
        if favorites_count == 0:
            st.caption("Здесь будут ваши сохранённые фильмы, книги и музыка.")
        else:
            favorites_by_type = {content_type: [] for content_type in CONTENT_LABELS}
            for item in st.session_state.favorites.values():
                favorites_by_type.setdefault(item["type"], []).append(item)

            tab_labels = [CONTENT_LABELS[content_type] for content_type in CONTENT_LABELS]
            for tab, content_type in zip(st.tabs(tab_labels), CONTENT_LABELS):
                with tab:
                    items = favorites_by_type.get(content_type, [])
                    if not items:
                        st.caption("Пока ничего не добавлено.")
                    else:
                        for item in items:
                            item_url = build_external_links(
                                item["type"],
                                item["title"],
                                item.get("info", ""),
                            )[0][1]
                            item_title = html.escape(str(translate_to_russian(item["title"])))
                            st.markdown(
                                f'• <a href="{html.escape(item_url, quote=True)}" target="_blank" rel="noopener noreferrer">{item_title}</a>',
                                unsafe_allow_html=True,
                            )
                            render_favorite_platform_links(item)
                            continue
                            st.markdown(f"• {translate_to_russian(item['title'])}")

            for content_type, items in ():
                if not items:
                    continue
                st.caption(CONTENT_LABELS.get(content_type, content_type))
                for item in items:
                    render_favorite_platform_links(item)
                    continue
                    item_url = build_external_links(
                        item["type"],
                        item["title"],
                        item.get("info", ""),
                    )[0][1]
                    item_title = html.escape(str(translate_to_russian(item["title"])))
                    st.markdown(
                        f'• <a href="{html.escape(item_url, quote=True)}" target="_blank" rel="noopener noreferrer">{item_title}</a>',
                        unsafe_allow_html=True,
                    )

            favorites_by_type = {}

            for content_type, items in favorites_by_type.items():
                if not items:
                    continue
                st.markdown(f"**{CONTENT_LABELS.get(content_type, content_type)}**")
                for item in items:
                    st.markdown(f"• {translate_to_russian(item['title'])}")

            st.markdown("<div style='height: 48px;'></div>", unsafe_allow_html=True)
            if st.button("Очистить избранное", key="clear_favorites"):
                st.session_state.favorites = {}
                st.toast("Избранное очищено")
                st.rerun()

apply_interface_settings(ui_theme, ui_font, ui_text_size)

# --- КНОПКИ КАТЕГОРИЙ ---
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🎬 Найти Фильмы"): st.session_state.target = 'movie'
with col2:
    if st.button("📚 Найти Книги"): st.session_state.target = 'book'
with col3:
    if st.button("🎵 Найти Музыку"): st.session_state.target = 'music'

# --- ВЫВОД РЕЗУЛЬТАТОВ ---
if 'target' in st.session_state:
    target = st.session_state.target
    st.subheader(f"Лучшие рекомендации: {CONTENT_LABELS.get(target, target)}")

    with st.spinner('ИИ сопоставляет ваш профиль с базой данных...'):
        results = rec_sys.get_recommendations(df, user_query, target)

        for _, row in results.iterrows():
            base_score = row['score']
            score_display = int(70 + (base_score * 30))
            score_display = min(max(score_display, 65), 98)
            item = build_favorite_item(target, row, score_display)
            render_content_card(item, button_key_prefix=f"results_{target}")

selected_favorite_id = None
if selected_favorite_id and selected_favorite_id in st.session_state.favorites:
    st.markdown("---")
    st.subheader("Выбранное из избранного")
    render_content_card(
        st.session_state.favorites[selected_favorite_id],
        button_key_prefix="selected_favorite",
    )

if st.session_state.favorites:
    st.markdown("---")
    favorites_by_type = {content_type: [] for content_type in CONTENT_LABELS}
    for item in st.session_state.favorites.values():
        favorites_by_type.setdefault(item["type"], []).append(item)

    tab_labels = [CONTENT_LABELS[content_type] for content_type in CONTENT_LABELS]
    for tab, content_type in zip(st.tabs(tab_labels), CONTENT_LABELS):
        with tab:
            items = favorites_by_type.get(content_type, [])
            if not items:
                st.caption("В этой вкладке пока ничего нет.")
            else:
                for item in items:
                    render_content_card(item, button_key_prefix=f"favorites_{content_type}")
    st.subheader("❤️ Ваше избранное")
```

## src/survey_logic.py

```python
QUESTIONS = [
    {
        "question": "Какой мир вам интереснее?",
        "options": {
            "Будущее, технологии и неон": "cyberpunk technology future neon industrial",
            "Магия, легенды и средневековье": "fantasy magic dragons medieval sword",
            "Современная реальная жизнь": "modern life realistic contemporary",
            "Мир после катастрофы": "post-apocalyptic survival wasteland ruins",
        },
    },
    {
        "question": "Какое настроение вы хотите получить?",
        "options": {
            "Спокойная грусть и ностальгия": "melancholy sad nostalgic peaceful",
            "Драйв, энергия и адреналин": "action energetic fast aggressive",
            "Тайна, размышления и интрига": "mystery complex philosophical psychological",
            "Уют, расслабление и спокойствие": "cozy chill relaxing lofi calm",
        },
    },
    {
        "question": "Какой темп вам ближе?",
        "options": {
            "Быстрый и динамичный": "fast-paced energetic high-tempo dynamic",
            "Медленный и атмосферный": "slow-paced meditative deep atmospheric",
            "Необычный и непредсказуемый": "unpredictable experimental progressive",
        },
    },
    {
        "question": "Какой уровень сложности выбрать?",
        "options": {
            "Легкое развлечение": "simple easy fun entertainment light",
            "Глубокое и серьезное произведение": "complex intellectual deep sophisticated",
            "Что-то странное и экспериментальное": "weird abstract surreal unique",
        },
    },
]
```

## src/data_loader.py

```python
import pandas as pd
import ast

def extract_genres(genres_str):
    try:
        # Превращаем строку '[{"id": 28, "name": "Action"}]' в список имен
        genres = ast.literal_eval(genres_str)
        return ", ".join([g['name'] for g in genres])
    except:
        return "Кино, Драма"

def load_and_clean_data():
    # 1. ФИЛЬМЫ
    movies_path = 'data/raw/tmdb_5000_movies.csv'
    if pd.io.common.file_exists(movies_path):
        movies = pd.read_csv(movies_path)
        # Очищаем жанры для красоты
        movies['info'] = movies['genres'].apply(extract_genres)
        # Объединяем ВСЁ: название + описание + жанры для ИИ
        movies['combined'] = movies['title'] + " " + movies['overview'].fillna('') + " " + movies['info']
        movies['rating'] = pd.to_numeric(movies.get('vote_average', 0), errors='coerce')
        movies['rating_label'] = movies['rating'].round(1).astype(str) + "/10"
    else:
        movies = pd.read_csv('data/raw/tmdb_5000_credits.csv')
        movies['info'] = 'Боевик, Приключения'
        movies['combined'] = movies['title'] + " movie action adventure"
        movies['rating'] = 0
        movies['rating_label'] = "по совпадению"
    movies['type'] = 'movie'

    # 2. МУЗЫКА
    music = pd.read_csv('data/raw/dataset.csv')
    music = music[['track_name', 'artists', 'album_name', 'track_genre', 'popularity']].copy()
    music.columns = ['title', 'info', 'album', 'genre', 'rating']
    music['type'] = 'music'
    music['rating'] = pd.to_numeric(music['rating'], errors='coerce')
    music['rating_label'] = music['rating'].fillna(0).round(0).astype(int).astype(str) + "/100"
    music['combined'] = music['title'] + " " + music['info'] + " " + music['album'] + " " + music['genre']

    # 3. КНИГИ
    books = pd.read_csv(
        'data/raw/books.csv',
        dtype={'isbn': str, 'isbn13': str},
        on_bad_lines='skip',
    )
    books = books[['title', 'authors', 'isbn', 'isbn13', 'average_rating']].copy()
    books.columns = ['title', 'info', 'isbn', 'isbn13', 'rating']
    books['type'] = 'book'
    books['rating'] = pd.to_numeric(books['rating'], errors='coerce')
    books['rating_label'] = books['rating'].round(1).astype(str) + "/5"
    books['combined'] = books['title'] + " " + books['info']

    full_df = pd.concat([movies.head(1000), music.head(1000), books.head(1000)], ignore_index=True)
    return full_df.fillna("unknown")
```

## src/recommender.py

```python
import os
import pickle
import sys
import types
import importlib.machinery
from pathlib import Path
import transformers.utils.import_utils as transformers_import_utils


class _InterpolationMode:
    NEAREST = "nearest"
    NEAREST_EXACT = "nearest_exact"
    BOX = "box"
    BILINEAR = "bilinear"
    HAMMING = "hamming"
    BICUBIC = "bicubic"
    LANCZOS = "lanczos"


class _ImageReadMode:
    UNCHANGED = "unchanged"
    GRAY = "gray"
    GRAY_ALPHA = "gray_alpha"
    RGB = "rgb"
    RGB_ALPHA = "rgb_alpha"


def _decode_image(*args, **kwargs):
    raise ImportError("torchvision image decoding is disabled for this text-only app.")


def _pil_to_tensor(*args, **kwargs):
    raise ImportError("torchvision image transforms are disabled for this text-only app.")


_torchvision_stub = types.ModuleType("torchvision")
_torchvision_stub.__spec__ = importlib.machinery.ModuleSpec("torchvision", loader=None)
_torchvision_stub.__path__ = []
_torchvision_transforms_stub = types.ModuleType("torchvision.transforms")
_torchvision_transforms_stub.__spec__ = importlib.machinery.ModuleSpec("torchvision.transforms", loader=None)
_torchvision_transforms_stub.__path__ = []
_torchvision_transforms_stub.InterpolationMode = _InterpolationMode
_torchvision_transforms_functional_stub = types.ModuleType("torchvision.transforms.functional")
_torchvision_transforms_functional_stub.__spec__ = importlib.machinery.ModuleSpec(
    "torchvision.transforms.functional",
    loader=None,
)
_torchvision_transforms_functional_stub.pil_to_tensor = _pil_to_tensor
_torchvision_transforms_v2_stub = types.ModuleType("torchvision.transforms.v2")
_torchvision_transforms_v2_stub.__spec__ = importlib.machinery.ModuleSpec("torchvision.transforms.v2", loader=None)
_torchvision_transforms_v2_stub.__path__ = []
_torchvision_transforms_v2_functional_stub = types.ModuleType("torchvision.transforms.v2.functional")
_torchvision_transforms_v2_functional_stub.__spec__ = importlib.machinery.ModuleSpec(
    "torchvision.transforms.v2.functional",
    loader=None,
)
_torchvision_io_stub = types.ModuleType("torchvision.io")
_torchvision_io_stub.__spec__ = importlib.machinery.ModuleSpec("torchvision.io", loader=None)
_torchvision_io_stub.ImageReadMode = _ImageReadMode
_torchvision_io_stub.decode_image = _decode_image
_torchvision_stub.transforms = _torchvision_transforms_stub
_torchvision_stub.io = _torchvision_io_stub
_torchvision_transforms_stub.functional = _torchvision_transforms_functional_stub
_torchvision_transforms_stub.v2 = _torchvision_transforms_v2_stub
_torchvision_transforms_v2_stub.functional = _torchvision_transforms_v2_functional_stub
sys.modules.setdefault("torchvision", _torchvision_stub)
sys.modules.setdefault("torchvision.transforms", _torchvision_transforms_stub)
sys.modules.setdefault("torchvision.transforms.functional", _torchvision_transforms_functional_stub)
sys.modules.setdefault("torchvision.transforms.v2", _torchvision_transforms_v2_stub)
sys.modules.setdefault("torchvision.transforms.v2.functional", _torchvision_transforms_v2_functional_stub)
sys.modules.setdefault("torchvision.io", _torchvision_io_stub)


_original_is_package_available = transformers_import_utils._is_package_available


def _is_package_available_without_torchvision(pkg_name, return_version=False):
    if pkg_name == "torchvision":
        return (False, "N/A") if return_version else False
    return _original_is_package_available(pkg_name, return_version)


transformers_import_utils._is_package_available = _is_package_available_without_torchvision


def _build_safe_model_cache_dir():
    """
    Keep Hugging Face caches in an ASCII-only folder on Windows.
    """
    local_app_data = os.environ.get("LOCALAPPDATA")
    base_dir = Path(local_app_data) if local_app_data else Path.home()
    cache_dir = base_dir / "recsys_diploma_cache" / "hf"
    cache_dir.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("HF_HOME", str(cache_dir))
    os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(cache_dir / "hub"))
    os.environ.setdefault("TRANSFORMERS_CACHE", str(cache_dir / "transformers"))
    os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", str(cache_dir / "sentence_transformers"))

    for cache_path in (
        Path(os.environ["HUGGINGFACE_HUB_CACHE"]),
        Path(os.environ["TRANSFORMERS_CACHE"]),
        Path(os.environ["SENTENCE_TRANSFORMERS_HOME"]),
    ):
        cache_path.mkdir(parents=True, exist_ok=True)

    return os.environ["SENTENCE_TRANSFORMERS_HOME"]


MODEL_CACHE_DIR = _build_safe_model_cache_dir()

from sentence_transformers import SentenceTransformer, util

class ContentRecommender:
    def __init__(self):
        # Используем мультиязычную модель (понимает и русский, и английский)
        self.model = SentenceTransformer(
            'paraphrase-multilingual-MiniLM-L12-v2',
            cache_folder=MODEL_CACHE_DIR,
        )
        self.embeddings_path = 'models/embeddings.pkl'

    def create_embeddings(self, df):
        """Создает математические векторы для всей базы контента"""
        print("ИИ анализирует базу данных... это может занять пару минут (один раз).")
        sentences = df['combined'].tolist()
        embeddings = self.model.encode(sentences, convert_to_tensor=True, show_progress_bar=True)
        
        # Сохраняем, чтобы не пересчитывать при каждом запуске
        with open(self.embeddings_path, 'wb') as f:
            pickle.dump(embeddings, f)
        return embeddings

    def get_recommendations(self, df, query_text, content_type, top_k=10):
        # 1. Получаем базовые рекомендации через ИИ
        if os.path.exists(self.embeddings_path):
            with open(self.embeddings_path, 'rb') as f:
                corpus_embeddings = pickle.load(f)
        else:
            corpus_embeddings = self.create_embeddings(df)

        query_embedding = self.model.encode(query_text, convert_to_tensor=True)
        cos_scores = util.cos_sim(query_embedding, corpus_embeddings)[0]
        
        temp_df = df.copy()
        temp_df['score'] = cos_scores.cpu().tolist()
        
        # 2. ФИЛЬТРАЦИЯ И УСИЛЕНИЕ (Фикс "Романтики")
        # Отбираем нужный тип контента
        filtered = temp_df[temp_df['type'] == content_type].copy()
        
        # Если пользователь ищет постапокалипсис, добавим бонус за ключевые слова в описании
        important_words = query_text.lower().split()
        # Правильный вариант с использованием .str.contains
        # Правильный и безопасный поиск подстроки в Pandas
        for word in important_words:
            if len(word) > 4: 
                # .str.contains — это правильный способ искать текст в колонке
                mask = filtered['combined'].str.lower().str.contains(word.lower(), na=False)
                filtered.loc[mask, 'score'] += 0.1
        
        return filtered.sort_values(by='score', ascending=False).head(top_k)
```

