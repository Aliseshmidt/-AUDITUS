import datetime
import json
import re
import time
import io
import base64
import logging
import PyPDF2
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import openai
from sympy.codegen import Print

# импорты функций
from extract_links import extract_urls

# Selenium imports
import pickle
import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Отключаем предупреждения
import urllib3

# Глобальная переменная для драйвера
_driver = None
COOKIES_FILE = "ya_cookies.pkl"


urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ==========================================
# КОНФИГУРАЦИЯ API И МОДЕЛЕЙ
# ==========================================
LLM_API_KEY = "sk-oY0qKKWEexuk2SDJHztllQ"
# LLM_MODEL = "deepseek/deepseek-chat-v3-0324"
# LLM_NICK = "deepseek"

# LLM_MODEL = "t-tech/T-pro-it-2.0"
# LLM_NICK = 't_pro'

# LLM_MODEL = "qwen/qwen3-vl-30b-a3b-thinking"
# LLM_NICK = 'qwen'

LLM_MODEL = 'openai/gpt-oss-120b'
LLM_NICK = 'gpt'

# Инициализация клиентов
client = openai.OpenAI(api_key=LLM_API_KEY, base_url="https://api.vsellm.ru/v1")
logging.info("Загрузка модели SentenceTransformer для реранкинга...")
# embedding_model = SentenceTransformer("all-MiniLM-L6-v2")





# ==========================================
# МОДУЛЬ 1: УТИЛИТЫ И ПАРСИНГ
# ==========================================
import unicodedata

import re
import json
import logging


def extract_json_from_response(text: str) -> str:
    # 1. Очистка от непечатных символов (оставляем только пробельные)
    text = ''.join(ch for ch in text if ch.isprintable() or ch in '\n\r\t')

    # 2. Извлечение JSON-блока из маркеров ```json ... ```
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if match:
        json_str = match.group(1).strip()
    else:
        # Ищем первую '{' или '[' и находим сбалансированную закрывающую
        start = -1
        for i, ch in enumerate(text):
            if ch in '{[':
                start = i
                break
        if start == -1:
            return "{}"
        bracket = text[start]
        close_bracket = '}' if bracket == '{' else ']'
        count = 0
        for i, ch in enumerate(text[start:], start):
            if ch == bracket:
                count += 1
            elif ch == close_bracket:
                count -= 1
                if count == 0:
                    json_str = text[start:i + 1]
                    break
        else:
            json_str = text[start:]

    # 3. Сначала пробуем распарсить как есть
    try:
        json.loads(json_str)
        return json_str
    except json.JSONDecodeError:
        # 4. Исправляем True/False
        json_str = re.sub(r'\bTrue\b', 'true', json_str)
        json_str = re.sub(r'\bFalse\b', 'false', json_str)

        # 5. Убираем запятые перед } и ]
        json_str = re.sub(r',\s*}', '}', json_str)
        json_str = re.sub(r',\s*]', ']', json_str)

        # 6. Экранируем двойные кавычки внутри строк (основное исправление)
        #    Ищем все строки вида " ... " и экранируем в них кавычки, которые не экранированы
        #    Это сложно сделать одной регуляркой, используем простой алгоритм:
        def escape_quotes_in_strings(s: str) -> str:
            result = []
            in_string = False
            escape = False
            i = 0
            while i < len(s):
                ch = s[i]
                if not in_string:
                    result.append(ch)
                    if ch == '"':
                        in_string = True
                else:
                    if escape:
                        result.append(ch)
                        escape = False
                    elif ch == '\\':
                        result.append(ch)
                        escape = True
                    elif ch == '"':
                        # Проверяем следующий значимый символ
                        # Ищем ближайший непробельный в остатке строки
                        j = i + 1
                        while j < len(s) and s[j] in ' \t\n\r':
                            j += 1
                        next_char = s[j] if j < len(s) else ''
                        if next_char in (',', ':', ']', '}', ''):
                            # Это закрывающая кавычка
                            in_string = False
                            result.append(ch)
                        else:
                            # Экранируем
                            result.append('\\"')
                    else:
                        result.append(ch)
                i += 1
            return ''.join(result)

        json_str = escape_quotes_in_strings(json_str)

        # Повторная попытка парсинга (если не удастся, вернём как есть)
        try:
            json.loads(json_str)
        except json.JSONDecodeError as e:
            logging.warning(f"Additional JSON fix didn't help: {e}")

        return json_str

def process_pdf(filepath: str) -> str:
    try:
        pdf_reader = PyPDF2.PdfReader(filepath)
        text = "".join([page.extract_text() + "\n\n" for page in pdf_reader.pages])
        return text
    except Exception as e:
        logging.error(f"Ошибка чтения PDF: {e}")
        return ""


# ==========================================
# МОДУЛЬ 2: RAG – ПОЛУЧЕНИЕ ОТВЕТА АЛИСЫ AI ЧЕРЕЗ SELENIUM
# ==========================================
def init_driver(headless=True, use_cookies=True):
    """
    Инициализирует и возвращает экземпляр Chrome WebDriver.
    :param headless: запускать ли в фоновом режиме (без графического окна).
    :param use_cookies: пытаться ли загрузить ранее сохранённые cookies.
    """
    global _driver
    if _driver is None:
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless=new")  # новый headless-режим
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36")
        chrome_options.add_argument("--lang=ru-RU,ru;q=0.9")

        service = Service(ChromeDriverManager().install())
        _driver = webdriver.Chrome(service=service, options=chrome_options)
        _driver.set_page_load_timeout(30)
        logging.info("WebDriver инициализирован.")

        # Если нужно загрузить cookies, сначала открываем страницу,
        # чтобы домен был доступен для добавления cookies.
        if use_cookies and os.path.exists(COOKIES_FILE):
            _driver.get("https://ya.ru")
            load_cookies(_driver)
            _driver.refresh()
    return _driver


def close_driver():
    """Закрывает драйвер, если он был создан."""
    global _driver
    if _driver:
        _driver.quit()
        _driver = None
        logging.info("WebDriver закрыт.")


def save_cookies(driver):
    """Сохраняет cookies текущей сессии в файл."""
    with open(COOKIES_FILE, "wb") as f:
        pickle.dump(driver.get_cookies(), f)
    logging.info("Cookies сохранены в %s", COOKIES_FILE)


def load_cookies(driver):
    """Загружает cookies из файла и добавляет их в драйвер."""
    if not os.path.exists(COOKIES_FILE):
        return False
    with open(COOKIES_FILE, "rb") as f:
        cookies = pickle.load(f)
    for cookie in cookies:
        # Некоторые cookie могут быть с атрибутом 'sameSite', который не всегда поддерживается
        if 'sameSite' in cookie:
            del cookie['sameSite']
        driver.add_cookie(cookie)
    logging.info("Cookies загружены из %s", COOKIES_FILE)
    return True


def handle_captcha_manually(driver):
    """
    Проверяет наличие капчи на текущей странице.
    Если капча обнаружена, приостанавливает выполнение для ручного ввода.
    Возвращает True, если капча была.
    """
    current_url = driver.current_url.lower()
    has_captcha = (
            "captcha" in current_url or
            "showcaptcha" in current_url or
            len(driver.find_elements(By.ID, "captcha")) > 0 or
            len(driver.find_elements(By.CSS_SELECTOR, "form[action*='captcha']")) > 0
    )
    if has_captcha:
        logging.warning("⚠️ Обнаружена капча! Пройдите её в открывшемся окне браузера.")
        input("👉 После прохождения капчи нажмите Enter в этой консоли...")
        save_cookies(driver)
        return True
    return False


def get_alice_response(query: str, max_retries: int = 2) -> str:
    driver = init_driver(headless=False, use_cookies=True)
    wait = WebDriverWait(driver, 30)

    for attempt in range(max_retries + 1):
        try:
            logging.info(f"Поиск: '{query}' (попытка {attempt+1})")
            driver.get("https://ya.ru")
            if handle_captcha_manually(driver):
                driver.refresh()
                time.sleep(2)

            search_input = wait.until(EC.presence_of_element_located((By.ID, "text")))
            search_input.clear()
            search_input.send_keys(query + "\n")
            time.sleep(2)

            if handle_captcha_manually(driver):
                driver.refresh()
                time.sleep(2)
                continue

            # Переход на вкладку "Алиса AI"
            try:
                alice_tab = wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(@class,'HeaderNav-Tab')]//span[text()='Алиса AI']/.."))
                )
                alice_tab.click()
                logging.info("Перешли на вкладку 'Алиса AI'")
            except Exception as e:
                logging.warning(f"Не удалось кликнуть по вкладке 'Алиса AI': {e}")

            # Ожидание появления блока ответа
            try:
                content_div = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.FuturisMarkdown.FuturisProgressiveMarkdown"))
                )
                # Ждём индикатор окончания генерации
                WebDriverWait(driver, 25).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-end-streaming-block='true']"))
                )
                time.sleep(10)  # дополнительная пауза для полной отрисовки
                # Повторно получаем элемент
                content_div = driver.find_element(By.CSS_SELECTOR, "div.FuturisMarkdown.FuturisProgressiveMarkdown")
                text = content_div.text.strip()
                if text:
                    logging.info(f"✅ Ответ Алисы AI получен ({len(text)} символов).")
                    print("===================================РЕЗУЛЬТАТ АЛИСЫ===================================")
                    print(text)
                    return text
            except Exception as e:
                logging.warning(f"Не удалось извлечь ответ Алисы: {e}")

            # Fallback: органическая выдача
            logging.info("Пытаемся извлечь органическую выдачу.")
            results = []
            items = driver.find_elements(By.CSS_SELECTOR, "li.serp-item")
            for item in items[:3]:
                try:
                    title_elem = item.find_element(By.CSS_SELECTOR, "h2 a")
                    snippet_elem = item.find_element(By.CSS_SELECTOR, "div.OrganicText-LineClamped")
                    title = title_elem.text.strip()
                    snippet = snippet_elem.text.strip()
                    link = title_elem.get_attribute("href")
                    results.append(f"Заголовок: {title}\nСсылка: {link}\nСниппет: {snippet}")
                except:
                    continue
            if results:
                return "\n\n".join(results)
            else:
                logging.warning("Ни ответа Алисы, ни органических результатов.")
                return ""

        except Exception as e:
            logging.error(f"Ошибка: {e}")
            if attempt == max_retries:
                return ""
            time.sleep(5)
    return ""



# ==========================================
# МОДУЛЬ 3: MAP-REDUCE ПАЙПЛАЙН АНАЛИЗА
# ==========================================
def split_into_chunks(text: str, max_chars: int = 3000, overlap: int = 500) -> list:
    """
    Разбивает текст на чанки фиксированной длины (max_chars) с перекрытием overlap символов.
    Каждый следующий чанк начинается с последних overlap символов предыдущего чанка.
    """
    chunks = []
    start = 0
    text_len = len(text)

    # Проверка на случай, если overlap >= max_chars, чтобы избежать зацикливания
    if overlap >= max_chars:
        raise ValueError("Перекрытие должно быть меньше размера чанка")

    while start < text_len:
        end = min(start + max_chars, text_len)
        chunk = text[start:end]
        chunks.append(chunk)

        # Если достигли конца текста, выходим
        if end == text_len:
            break

        # Следующий чанк начнётся с позиции end - overlap
        next_start = end - overlap

        # Гарантируем, что стартовая позиция увеличивается (на случай очень маленького текста)
        if next_start <= start:
            next_start = start + 1  # или end, но лучше продвинуться вперёд

        start = next_start

    # print("==============================ALL CHUNCKS==============================")
    # print(chunks)
    # print(len(chunks))
    #
    # for c in chunks:
    #     print("==============================CURRENT CHUNCK==============================")
    #     print(c)
    return chunks


def ai_response(prompt, content):
    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": content}
        ]
    )
    raw = extract_json_from_response(resp.choices[0].message.content)
    try:
        print("===================================ОТВЕТ LLM===================================")
        print(json.loads(raw))
        return json.loads(raw)
    except json.JSONDecodeError as e:
        logging.error(f"JSON parse error: {e}\nRaw: {resp.choices[0].message.content}\nExtract: {raw}")
        return {}

def evaluate_chunk(chunk_text: str, chunk_id: int, name_doc: str):
    # АГЕНТ 1: ФИЛЬТР
    with open("prompts/prompt_filter.txt", "r", encoding='utf-8') as f:
        filter_prompt = f.read()

    has_requirements = ai_response(filter_prompt, chunk_text)
    print(has_requirements.items())
    resp_ind_1_2, resp_ind_3_4, resp_ind_5_6_7, resp_ind_8, resp_ind_10 = None, None, None, None, None

    # Индикаторы Требования и Процедуры (1) (2)
    if has_requirements.get('indicator_1') is True or has_requirements.get('indicator_2') is True:
        with open('prompts/extract_info/prompt_извлечь_требования_процедуры.txt', "r", encoding='utf-8') as f:
            prompt_ind_1_2 = f.read()

        resp_ind_1_2 = ai_response(prompt_ind_1_2, chunk_text)
    elif has_requirements.get('indicator_1') is False and has_requirements.get('indicator_2') is False:
        resp_ind_1_2 = None

    # Индикаторы Пакет документов и Сроки (3) (4)
    if has_requirements.get('indicator_3') is True or has_requirements.get('indicator_4') is True:
        with open('prompts/web_search/prompt_пакет_документов_сроки.txt', "r", encoding='utf-8') as f:
            prompt_web_search_3_4 = f.read()

        query_3_4_resp = ai_response(prompt_web_search_3_4, name_doc+chunk_text)
        query_3_4 = query_3_4_resp.get('query', '')
        if not query_3_4:
            logging.warning("Не удалось получить поисковый запрос от LLM")
            query_3_4 = query_3_4_resp
        query_3_4 += "\n\n ОБЯЗАТЕЛЬНО указывай пункты из найденных документов в интернете"
        alice_resp = get_alice_response(query_3_4)

        with open('prompts/analysis_indicators/prompt_пакет_документов_сроки.txt', "r", encoding='utf-8') as f:
            prompt_ind_3_4 = f.read()

        content_3_4 = f"ТЕКСТ АНАЛИЗИРУЕМОГО НПА:\n{chunk_text}\n\nРЕЗУЛЬТАТ ПОИСКА АНАЛОГОВ В ДРУГИХ РЕГИОНАХ:\n{alice_resp}"
        resp_ind_3_4 = ai_response(prompt_ind_3_4, content_3_4)
    elif has_requirements.get('indicator_3') is False and has_requirements.get('indicator_4') is False:
        resp_ind_3_4 = None

    # Индикаторы ЭПД Межвед и Доработка пакетов документов (5) (6) (7)
    if has_requirements.get('indicator_5') is True or has_requirements.get('indicator_6') is True or has_requirements.get('indicator_7') is True:
        with open('prompts/analysis_indicators/prompt_ЭПД_межвед_доработка.txt', "r", encoding='utf-8') as f:
            prompt_ind_5_6_7 = f.read()

        resp_ind_5_6_7 = ai_response(prompt_ind_5_6_7, chunk_text)
    elif has_requirements.get('indicator_5') is False and has_requirements.get('indicator_6') is False and has_requirements.get('indicator_7') is False:
        resp_ind_5_6_7 = None

    # Индикатор Актуальность законодательства (8)
    if has_requirements.get('indicator_8') is True:
        with open('prompts/web_search/prompt_актуальность_законодательства.txt', "r", encoding='utf-8') as f:
            prompt_web_search_8 = f.read()

        query_8 = ai_response(prompt_web_search_8, chunk_text)
        if isinstance(query_8, list):
            query_8 = "; ".join(query_8)
        elif isinstance(query_8, str):
            pass  # уже строка
        else:
            query_8 = str(query_8)
        alice_resp = get_alice_response(query_8)

        with open('prompts/analysis_indicators/prompt_актуальность_законодательства.txt', "r", encoding='utf-8') as f:
            prompt_ind_8 = f.read()

        content_8 = f"ТЕКСТ АНАЛИЗИРУЕМОГО НПА:\n{chunk_text}\n\nРЕЗУЛЬТАТ ПОИСКА:\n{alice_resp}"
        resp_ind_8 = ai_response(prompt_ind_8, content_8)
    else:
        resp_ind_8 = None

    # Индикатор Понятные требования (10)
    with open('prompts/analysis_indicators/prompt_понятные_требования.txt', "r", encoding='utf-8') as f:
        prompt_ind_10 = f.read()

    resp_ind_10 = ai_response(prompt_ind_10, chunk_text)

    return resp_ind_1_2, resp_ind_3_4, resp_ind_5_6_7, resp_ind_8, resp_ind_10


def aggregate_results(chunk_results: list) -> dict:
    logging.info("Слияние результатов Map-Reduce...")
    grouped = {}
    for chunk in chunk_results:
        if not chunk:
            continue
        for ind in chunk.get("indicators", []):
            grouped.setdefault(str(ind.get("indicator_id")), []).append(ind)

    final_report = {"indicators": []}
    priorities = {"соблюден": 3, "частично соблюден": 2, "не соблюден": 1, "нет данных": 0, "": 0}

    for ind_id, items in grouped.items():
        best_status = max(items, key=lambda x: priorities.get(x.get("status", "").lower(), 0)).get("status", "нет данных").lower()
        merged_ev, merged_exp = [], []

        target_statuses = (
            ["соблюден", "частично соблюден"]
            if best_status in ["соблюден", "частично соблюден"]
            else [best_status]
        )

        for item in items:
            if item.get("status", "").lower() in target_statuses:
                if item.get("evidence"):
                    merged_ev.extend(item["evidence"])
                if item.get("explanation"):
                    merged_exp.append(f"[{item.get('status').upper()}]: {item['explanation']}")

        final_report["indicators"].append({
            "indicator_id": int(ind_id),
            "indicator_name": items[0].get("indicator_name", ""),
            "status": best_status,
            "evidence": merged_ev,
            "explanation": " | ".join(merged_exp)
        })
    return final_report


# ==========================================
# ТОЧКА ВХОДА
# ==========================================
if __name__ == "__main__":
    for j in range(5, 8):
        if j==3:
            continue
        print(datetime.datetime.now())
        print(j)
        start = datetime.datetime.now()
        doc_id = j
        doc_path = f'data/{doc_id}.pdf'   # замените на свой путь

        # 1. Чтение PDF
        full_text = process_pdf(doc_path)
        if not full_text:
            exit("Текст не найден.")

        links = extract_urls(full_text)
        print(links)

        # # 2. Разбивка на чанки
        chunks = split_into_chunks(full_text)

        #
        # 3. Map-анализ
        results_1_2 = []
        results_3_4 = []
        results_5_6_7 = []
        results_8 = []
        results_10 = []
        for i, chunk in enumerate(chunks):
            resp_ind_1_2, resp_ind_3_4, resp_ind_5_6_7, resp_ind_8, resp_ind_10 = evaluate_chunk(chunk, i + 1, full_text[:1000])
            if resp_ind_1_2:
                results_1_2.append(resp_ind_1_2)
            if resp_ind_3_4:
                results_3_4.append(resp_ind_3_4)
            if resp_ind_5_6_7:
                results_5_6_7.append(resp_ind_5_6_7)
            if resp_ind_8:
                results_8.append(resp_ind_8)
            if resp_ind_10:
                results_10.append(resp_ind_10)
            time.sleep(3)

        # Индикатор Практика применимости (9)
        with open('prompts/web_search/prompt_учет_практики_применения.txt', "r", encoding='utf-8') as f:
            prompt_web_search_9 = f.read()

        query_9_resp = ai_response(prompt_web_search_9, full_text[:2000])
        query_9 = query_9_resp.get('query', '')
        if not query_9:
            logging.warning("Не удалось получить поисковый запрос от LLM")
            query_9 = query_9_resp
        query_9 += " Результаты применения практики \n Используй только эти источники для поиска: mos.ru, rbc.ru, iz.ru, pravo.ru, interfax.ru, ria.ru, gazeta.ru, m24.ru, kommersant.ru, garant.ru, gorod.mos.ru."
        alice_resp_9 = get_alice_response(query_9)

        with open('prompts/analysis_indicators/prompt_учет_практики_применения.txt', "r", encoding='utf-8') as f:
            prompt_ind_9 = f.read()

        content_9 = f"СУТЬ АНАЛИЗИРУЕМОГО НПА:\n{full_text[:2000]}\n\nРЕЗУЛЬТАТ ПОИСКА ПРАКТИКИ ПРИМЕНЕНИЯ:\n{alice_resp_9}"
        resp_ind_9 = ai_response(prompt_ind_9, content_9)

        # Индикаторы Требования и Процедуры (1) (2)
        requirements = ''
        procedures = ''
        for res in results_1_2:
            for req in res['requirements']:
                requirements += req['text']
                requirements += '\n'
            for proc in res['procedures']:
                procedures += proc['text']
                procedures += '\n'

        # Индикатор Избыточные требования (2)
        prompt_web_search_2 = f'В каких актуальных документах (вышестоящих федеральных законов, постановлений правительства или других региональных актов) встречаются следующие требования?:\n{requirements}\n\nНАЗВАНИЕ АНАЛИЗИРУЕМОГО НПА:\n{full_text[:2000]}'

        alice_resp_2 = get_alice_response(prompt_web_search_2)

        with open('prompts/analysis_indicators/prompt_отсутствие_дублирования_требований.txt', "r", encoding='utf-8') as f:
            prompt_ind_2 = f.read()

        content_2 = f"ТРЕБОВАНИЯ АНАЛИЗИРУЕМОГО НПА:\n{requirements}\n\nРЕЗУЛЬТАТ ПОИСКА:\n{alice_resp_2}"
        resp_ind_2 = ai_response(prompt_ind_2, content_2)

        # Индикатор Избыточные процедуры (1)
        with open('prompts/analysis_indicators/prompt_отсутствие_избыточных_процедур.txt', "r", encoding='utf-8') as f:
            prompt_ind_1 = f.read()

        content_1 = f"ПРОЦЕДУРЫ АНАЛИЗИРУЕМОГО НПА:\n{procedures}"
        resp_ind_1 = ai_response(prompt_ind_1, content_1)

        final_text = f'НАЙДЕННЫЕ ПРОЦЕДУРЫ В ТЕКСТЕ НПА:\n{procedures}\n\nНАЙДЕННЫЕ ТРЕБОВАНИЯ В ТЕКСТЕ НПА:\n{requirements}\n\n'
        if resp_ind_1:
            status = resp_ind_1.get("status")
            explanation = resp_ind_1.get("explanation")
            evidence = resp_ind_1.get("evidence")

            final_text += f"1. Отсутствие избыточных процедур\n"
            final_text += f"Вердикт: {status if status else 'не указан'}\n"

            if explanation:
                final_text += f"Обоснование: {explanation}\n"

            if evidence and isinstance(evidence, list):
                final_text += "Доказательства:\n"
                for ev in evidence:
                    quote = ev.get("quote") if isinstance(ev, dict) else None
                    ref = ev.get("reference") if isinstance(ev, dict) else None
                    if quote:
                        line = f"  - Цитата: {quote}"
                        if ref:
                            line += f", Источник: {ref}"
                        final_text += line + "\n"
            final_text += "\n"

        if resp_ind_2:
            status = resp_ind_2.get("status")
            explanation = resp_ind_2.get("explanation")
            final_text += f"2. Отсутствие дублирования требований\n"
            final_text += f"Вердикт: {status if status else 'не указан'}\n"
            if explanation:
                final_text += f"Обоснование: {explanation}\n"
            final_text += f"НАЙДЕННАЯ ИНФОРМАЦИЯ В ИНТЕРНЕТЕ:\n{alice_resp_2}\n"
            final_text += "\n"

        if results_3_4:
            for chunk_res in results_3_4:
                if isinstance(chunk_res, list):
                    for ind in chunk_res:
                        if isinstance(ind, dict):
                            ind_id = ind.get("indicator_id")
                            ind_name = ind.get("indicator_name")
                            status = ind.get("status")
                            explanation = ind.get("explanation")
                            evidence = ind.get("evidence")

                            final_text += f"{ind_id}. {ind_name}\n"
                            final_text += f"Вердикт: {status if status else 'не указан'}\n"

                            if explanation:
                                final_text += f"Обоснование: {explanation}\n"

                            if evidence and isinstance(evidence, list):
                                final_text += "Доказательства:\n"
                                for ev in evidence:
                                    if isinstance(ev, dict):
                                        quote = ev.get("quote")
                                        ref = ev.get("reference")
                                        if quote:
                                            line = f"  - Цитата: {quote}"
                                            if ref:
                                                line += f", Источник: {ref}"
                                            final_text += line + "\n"
                            final_text += "\n"

        if results_5_6_7:
            for chunk_res in results_5_6_7:
                if isinstance(chunk_res, dict) and "indicators" in chunk_res:
                    indicators = chunk_res.get("indicators")
                    if isinstance(indicators, list):
                        for ind in indicators:
                            if isinstance(ind, dict):
                                ind_id = ind.get("indicator_id")
                                ind_name = ind.get("indicator_name")
                                status = ind.get("status")
                                explanation = ind.get("explanation")
                                evidence = ind.get("evidence")

                                final_text += f"{ind_id}. {ind_name}\n"
                                final_text += f"Вердикт: {status if status else 'не указан'}\n"

                                if explanation:
                                    final_text += f"Обоснование: {explanation}\n"

                                if evidence and isinstance(evidence, list):
                                    final_text += "Доказательства:\n"
                                    for ev in evidence:
                                        if isinstance(ev, dict):
                                            quote = ev.get("quote")
                                            ref = ev.get("reference")
                                            if quote:
                                                line = f"  - Цитата: {quote}"
                                                if ref:
                                                    line += f", Источник: {ref}"
                                                final_text += line + "\n"
                                final_text += "\n"

        if results_8:
            for res in results_8:
                if isinstance(res, dict):
                    ind_id = res.get("indicator_id")
                    ind_name = res.get("indicator_name")
                    status = res.get("status")
                    explanation = res.get("explanation")
                    evidence = res.get("evidence")

                    final_text += f"{ind_id}. {ind_name}\n"
                    final_text += f"Вердикт: {status if status else 'не указан'}\n"

                    if explanation:
                        final_text += f"Обоснование: {explanation}\n"

                    if evidence and isinstance(evidence, list):
                        final_text += "Доказательства:\n"
                        for ev in evidence:
                            if isinstance(ev, dict):
                                quote = ev.get("quote")
                                ref = ev.get("reference")
                                if quote:
                                    line = f"  - Цитата: {quote}"
                                    if ref:
                                        line += f", Источник: {ref}"
                                    final_text += line + "\n"
                    final_text += "\n"

        if resp_ind_9:
            status = resp_ind_9.get("status")
            explanation = resp_ind_9.get("explanation")
            final_text += f"9. Учет практики применения / востребованности \n"
            final_text += f"Вердикт: {status if status else 'не указан'}\n"
            if explanation:
                final_text += f"Обоснование: {explanation}\n"
            final_text += f"НАЙДЕННАЯ ИНФОРМАЦИЯ В ИНТЕРНЕТЕ:\n{alice_resp_9}\n"
            final_text += "\n"

        if results_10:
            for res in results_10:
                if isinstance(res, dict):
                    ind_id = res.get("indicator_id")
                    ind_name = res.get("indicator_name")
                    status = res.get("status")
                    explanation = res.get("explanation")
                    evidence = res.get("evidence")

                    final_text += f"{ind_id}. {ind_name}\n"
                    final_text += f"Вердикт: {status if status else 'не указан'}\n"

                    if explanation:
                        final_text += f"Обоснование: {explanation}\n"

                    if evidence and isinstance(evidence, list):
                        final_text += "Доказательства:\n"
                        for ev in evidence:
                            if isinstance(ev, dict):
                                quote = ev.get("quote")
                                ref = ev.get("reference")
                                if quote:
                                    line = f"  - Цитата: {quote}"
                                    if ref:
                                        line += f", Источник: {ref}"
                                    final_text += line + "\n"
                    final_text += "\n"

        # 4. Сохранение результатов
        with open(f"results/report_{doc_id}_{LLM_NICK}.txt", "w", encoding="utf-8") as f:
            f.write(final_text)
        end = datetime.datetime.now()
        print(start, "\n", end, f"\nDuration analysis: {end - start}")
    close_driver()
    print('✅ Анализ завершен')
    print(datetime.datetime.now())