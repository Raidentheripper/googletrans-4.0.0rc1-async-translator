import time
import asyncio
import re
from googletrans import Translator, LANGUAGES

# Налаштування програми
FILENAME = "steve_jobs.txt"  # назва файлу з текстом (варіант 4)
TARGET_LANG = "fr"           # мова перекладу: fr = French (французька)

# Створюємо об'єкт перекладача
translator = Translator()

# Словник: код мови -> назва (наприклад: "en" -> "english")
CODE_TO_NAME = {code: name for code, name in LANGUAGES.items()}

# Словник: назва мови -> код (наприклад: "english" -> "en")
NAME_TO_CODE = {name.lower(): code for code, name in LANGUAGES.items()}


def CodeLang(lang):
    """
    Якщо передано код мови (наприклад 'en') — повертає назву (English).
    Якщо передано назву мови (наприклад 'English') — повертає код (en).
    Працює з будь-яким регістром: 'EN', 'En', 'en', 'English', 'english'.
    """
    lang_lower = lang.lower()

    # Перевіряємо чи це код мови
    if lang_lower in CODE_TO_NAME:
        return CODE_TO_NAME[lang_lower].capitalize()

    # Перевіряємо чи це назва мови
    if lang_lower in NAME_TO_CODE:
        return NAME_TO_CODE[lang_lower]

    return f"Мову '{lang}' не знайдено."


def LangDetect(txt):
    """
    Визначає мову тексту txt.
    Повертає кортеж: (код мови, confidence).
    Наприклад: ('uk', 1.0) — означає українська з впевненістю 100%.
    """
    detected = translator.detect(txt)
    return detected.lang, detected.confidence


def TransLate(text, lang):
    """
    Перекладає текст text на мову lang.
    Параметр lang може бути кодом ('fr') або назвою ('French').
    Повертає перекладений текст або повідомлення про помилку.
    """
    lang_lower = lang.lower()

    if lang_lower in CODE_TO_NAME:
        code = lang_lower
    elif lang_lower in NAME_TO_CODE:
        code = NAME_TO_CODE[lang_lower]
    else:
        return f"Мову '{lang}' не знайдено."

    result = translator.translate(text, dest=code)
    return result.text


async def async_translate(text, lang):
    """
    Асинхронна версія TransLate.
    run_in_executor запускає синхронну функцію в окремому потоці,
    щоб не блокувати основний цикл подій asyncio.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, TransLate, text, lang)


async def async_detect(text):
    """
    Асинхронна версія LangDetect.
    Запускається в окремому потоці через run_in_executor.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, LangDetect, text)


async def translate_all_async(sentences, lang):
    """
    Перекладає всі речення та визначає мову ОДНОЧАСНО.
    asyncio.gather() запускає всі задачі паралельно.
    """
    tasks = [async_translate(s, lang) for s in sentences]
    detect_task = async_detect(" ".join(sentences))
    results = await asyncio.gather(*tasks, detect_task)
    translations = results[:-1]
    detected = results[-1]
    return translations, detected


def read_file(filename):
    """Читає текст з файлу. Повертає текст або None якщо файл не знайдено."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


def split_sentences(text):
    """Розбиває текст на окремі речення за символами . ! ?"""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def main():
    print("=" * 60)

    text = read_file(FILENAME)
    if text is None:
        print(f"Помилка: файл '{FILENAME}' не знайдено!")
        return

    print(f"Файл: {FILENAME}")
    print(f"Кількість символів: {len(text)}")

    sentences = split_sentences(text)
    print(f"Кількість речень: {len(sentences)}")

    print("=" * 60)

    lang_code, confidence = LangDetect(text)
    lang_name = CodeLang(lang_code)
    print(f"Мова оригіналу: {lang_name} ({lang_code}), confidence: {confidence}")
    print(f"\nОригінальний текст:\n{text}")

    print("=" * 60)

    target_name = CodeLang(TARGET_LANG)
    print(f"Мова перекладу: {target_name} ({TARGET_LANG})")

    # Синхронний переклад — речення перекладаються по черзі
    print("\n--- Синхронний переклад ---")
    start_sync = time.time()

    LangDetect(text)
    sync_translations = [TransLate(s, TARGET_LANG) for s in sentences]

    end_sync = time.time()

    print("\nПереклад (синхронний):")
    for t in sync_translations:
        print(t)
    print(f"\nЧас (синхронний): {end_sync - start_sync:.2f} сек.")

    # Асинхронний переклад — всі речення перекладаються одночасно
    print("\n--- Асинхронний переклад ---")
    start_async = time.time()

    async_translations, (lang_code_async, conf_async) = asyncio.run(
        translate_all_async(sentences, TARGET_LANG)
    )

    end_async = time.time()

    print("\nПереклад (асинхронний):")
    for t in async_translations:
        print(t)
    print(f"\nЧас (асинхронний): {end_async - start_async:.2f} сек.")

    print("=" * 60)
    diff = (end_sync - start_sync) - (end_async - start_async)
    print(f"Різниця у часі: {diff:.2f} сек.")
    print(f"Асинхронний режим швидший на {diff:.2f} сек.")


if __name__ == "__main__":
    main()