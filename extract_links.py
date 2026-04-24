import re
from typing import List

def extract_urls(text: str) -> List[str]:
    """
    Извлекает все URL из переданного текста.

    Поддерживает протоколы: http, https, ftp.
    Также находит ссылки, начинающиеся с www. (без протокола).

    Возвращает список уникальных URL в порядке обнаружения.
    """
    # Паттерн для поиска URL
    url_pattern = re.compile(
        r'\b(?:https?|ftp)://'               # протокол http, https, ftp
        r'[^\s<>"\'{}|\\^`\[\]]+'            # домен и путь (до пробела или спецсимвола)
        r'|'
        r'\bwww\.[^\s<>"\'{}|\\^`\[\]]+'     # ссылки вида www.example.com
        r'(?:\.[a-z]{2,})+'                  # доменная зона
        r'[^\s<>"\'{}|\\^`\[\]]*',           # остаток пути
        re.IGNORECASE
    )

    # Поиск всех совпадений
    raw_urls = url_pattern.findall(text)

    # Очистка: удаляем возможные завершающие знаки препинания
    cleaned_urls = []
    for url in raw_urls:
        # Убираем точку, запятую, скобки в конце (часто попадают из текста)
        url = re.sub(r'[.,;:!?)\]}]+$', '', url)
        cleaned_urls.append(url)

    # Убираем дубликаты, сохраняя порядок
    seen = set()
    unique_urls = []
    for url in cleaned_urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)

    return unique_urls