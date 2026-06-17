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
        movies['info'] = 'Action, Adventure'
        movies['combined'] = movies['title'] + " movie action adventure"
        movies['rating'] = 0
        movies['rating_label'] = "by match"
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
