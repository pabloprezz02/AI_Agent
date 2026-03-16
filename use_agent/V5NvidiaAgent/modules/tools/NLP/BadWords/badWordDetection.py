import requests
import re
import asyncio

from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import Language, parseLang, translate, isIsoLang, LanguageNotSupportedException
import V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing as lp


BAD_WORDS_RESOURCES = {
    'en': ['https://www.cs.cmu.edu/~biglou/resources/bad-words.txt'],
    'es': [
        'https://raw.githubusercontent.com/jfreddypuentes/spanlp/refs/heads/master/spanlp/dataset/ESP.txt',
        'https://raw.githubusercontent.com/censor-text/profanity-list/refs/heads/main/list/es.txt'
    ],
    'fr': ['https://raw.githubusercontent.com/darwiin/french-badwords-list/refs/heads/master/list.txt'],
}

BAD_WORDS_ADDITIONS = {
    'es': ['puto', 'mierda', 'cabron']
}


def _getBWFiles(lang: str):
    return BAD_WORDS_RESOURCES[lang]


def _getAdditionBadWords(lang: str):
    try:
        return BAD_WORDS_ADDITIONS[lang]
    except:
        return []


def _getBadWords(language: str) -> list[str]:
    files = _getBWFiles(language)
    additions = _getAdditionBadWords(language)
    badWords = set(additions)
    for file in files:
        newWords = set(line.strip() for line in requests.get(file).text.strip().split('\n'))
        badWords = (badWords | newWords)
    return list(badWords)
    

def _detectBadWordsInSentence(sentence: str, badWordsList: list[str]) -> list[tuple[str, int]]:
    badWordsInSentence = []
    sentence = sentence.lower()

    for badWord in set(badWordsList):
        regex = fr'\b{re.escape(badWord)}\b'
        count = len(re.findall(regex, sentence))
        if count > 0:
            badWordsInSentence.append((badWord, count))
    return badWordsInSentence


def detectBadWords(texts: str | list[str], language: str = 'english') -> list[list[tuple[str, int]]]:
    toDetect = []
    if isinstance(texts, str): toDetect = [texts]
    elif isinstance(texts, list): toDetect = texts
    else: raise TypeError(f'{texts} is not a string or a list of string.')

    badWords = []
    try:
        lang = lp.getLanguageISOCode(language)
        badWords = _getBadWords(lang)
    except (LanguageNotSupportedException, KeyError):
        badWords = []
    finally:
        return [_detectBadWordsInSentence(text, badWords) for text in toDetect]
    

def getEnglishBadWordsTranslated(lang: str):
    if not isIsoLang(lang): return []
    englishBWS = _getBadWords('en')
    return asyncio.run(translate(englishBWS, lang))
