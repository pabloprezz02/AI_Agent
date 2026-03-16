import pyphen
from nltk.tokenize import word_tokenize
import numpy as np

from V5NvidiaAgent.modules.tools.NLP.Normalizer.TextNormalizer import UNIVERSAL_TAGSET
from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import getLanguageISOCode
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector

# ? REFERENCES: https://www.baeldung.com/cs/syllabification-nltk-pyphen

WORDS_TAGSET = [tag for tag in UNIVERSAL_TAGSET if tag not in ['PUNCT', 'SYM', 'X']]

def _getPyphenObject(language: str) -> pyphen.Pyphen:
    try:
        isoCode = getLanguageISOCode(language)
        return pyphen.Pyphen(lang=isoCode)
    except:
        return pyphen.Pyphen(lang='en')


def _syllablifyWord(word: str, pyphenObject: pyphen.Pyphen, SEPARATOR: str) -> list[str]:
    return pyphenObject.inserted(word, hyphen=SEPARATOR).split(SEPARATOR)


def _syllablifyText(text: str, pyphenObject: pyphen.Pyphen, SEPARATOR: str = '.') -> list[list[str]]:
    wordsInText = word_tokenize(text)
    return [_syllablifyWord(word, pyphenObject, SEPARATOR) for word in wordsInText]


def _clearText(text: str, language: str) -> str:
    return text


def _countTextSyllables(text: str, language: str, pyphenObj: pyphen.Pyphen | None = None) -> int:
    cleanText = _clearText(text, language)
    pyphenObject = pyphenObj if pyphenObj is not None else _getPyphenObject(language)
    syllablifyedText = _syllablifyText(cleanText, pyphenObject)
    plainedSylText = [syllable for wordSyl in syllablifyedText for syllable in wordSyl]
    return len(plainedSylText)


def _countCorpusSyllables(corpus: list[str], language: str) -> int:
    count = 0
    pyphenObject = _getPyphenObject(language)
    for text in corpus:
        count += _countTextSyllables(text, language, pyphenObject)
    return count


def countSyllables(texts: str | list[str], language: str | None = None) -> int:
    if isinstance(texts, str):
        return _countTextSyllables(texts, language)
    return _countCorpusSyllables(texts, language)


def countSyllablesDifLangs(texts: list[str], languages: list[str] | None = None) -> int:
    if languages is None:
        languages = LanguageDetector.detectLanguagesNotAppended(texts)

    classifiedTexts = LanguageDetector.classifyByLanguage(detectedLanguages=languages)
    count = 0
    for lang in classifiedTexts.keys():
        langTexts = [texts[i] for i in classifiedTexts[lang]]
        count += countSyllables(langTexts, lang)
    return count


def getEachSyllableCount(texts: list[str], languages: list[str] | None = None) -> list[int]:
    if languages is None:
        languages = LanguageDetector.detectLanguagesNotAppended(texts)
    
    classifiedTexts = LanguageDetector.classifyByLanguage(detectedLanguages=languages)
    syllablesPerText = np.zeros(len(texts))

    for lang in classifiedTexts.keys():
        indexes = classifiedTexts[lang]
        textsToCount = [texts[i] for i in indexes]
        pyphenObj = _getPyphenObject(lang)
        syllables = [_countTextSyllables(text, lang, pyphenObj) for text in textsToCount]
        for i in range(len(syllables)):
            syllablesPerText[indexes[i]] = syllables[i]
    return list(syllablesPerText)