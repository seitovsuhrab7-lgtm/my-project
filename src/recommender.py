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
