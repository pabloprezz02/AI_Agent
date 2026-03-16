import V5NvidiaAgent.modules.tools.NLP.Syllables.calculations.syllable_count as sc
from nltk.tokenize import word_tokenize, sent_tokenize
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector
import pandas as pd
import numpy as np


def _get_text_difficulty(text: str, lang: str | None = None, numSyllables: int | None = None) -> float:

    if lang is None and numSyllables is None:
        raise Exception()

    numWords = len(word_tokenize(text))
    numSents = len(sent_tokenize(text))
    numSyllables = sc.countSyllables(text, lang) if numSyllables is None else numSyllables

    if numWords == 0 or numSents == 0:
        return 0.0

    ASL = numWords / numSents
    ASW = numSyllables / numWords
    return 206.835 - (1.015 * ASL) - (84.6 * ASW)


def _get_same_lang_difficulty(texts: list[str], lang: str):
    if isinstance(texts, str): texts = [texts]
    return [_get_text_difficulty(text, lang) for text in texts]


def _get_language_col(texts: list[str]) -> list[str]:
    key = 'texts'
    df = pd.DataFrame({key: texts})
    df = LanguageDetector.detectLanguages(df, [key])
    return df[LanguageDetector.getLangISOKey(key)].to_list()


def get_texts_difficulty(texts: list[str] | str, languageColumn: list[str] | None = None) -> list[float]:
    if isinstance(texts, str): texts = [texts]
    if languageColumn is None:
        languageColumn = _get_language_col(texts)

    groups = LanguageDetector.classifyByLanguage(languageColumn)
    difficulties = np.zeros(len(texts))
    for lang in groups.keys():
        groupTexts = [texts[i] for i in groups[lang]]
        langDifs = _get_same_lang_difficulty(groupTexts, lang)
        langGroup = groups[lang]
        for i in range(len(langGroup)):
            difficulties[langGroup[i]] = langDifs[i]
    return difficulties.tolist()
