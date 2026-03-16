import pandas as pd
from enum import Enum
from googletrans import Translator, LANGUAGES
import math
import asyncio

_NAME = 'name'
_POSSIBILITES = 'pos'
_ISO = 'iso'


class Language(Enum):
                        # FullName    ISO639  OTHERS ->
    ENGLISH =   {
        _NAME: 'English',
        _POSSIBILITES:  ['english',   'en',   'eng'], 
        _ISO: 'en'
    }
    
    SPANISH =   {
        _NAME: 'Spanish',
        _POSSIBILITES:  ['spanish',   'es',   'esp',  'spa',  'español',  'espanol'], 
        _ISO: 'es'
    }
    
    FRENCH =    {
        _NAME: 'French',
        _POSSIBILITES:  ['french',    'fr',   'frn'], 
        _ISO: 'fr'
    }

    GERMAN =    {
        _NAME: 'German',
        _POSSIBILITES:  ['german',    'de',   'ger',  'deutsch'], 
        _ISO: 'de'
    }
    
    ITALIAN =   {
        _NAME: 'Italian',
        _POSSIBILITES:  ['italian',   'it',   'italiano'], 
        _ISO: 'it'
    }

    def getName(self) -> str:
        return self.value[_NAME]

    def getISO(self) -> str:
        return self.value[_ISO]
    
    def isLanguage(self, langStr: str) -> bool:
        langStr = langStr.lower()
        if langStr in self.value[_POSSIBILITES]:
            return True
        return False


class LanguageNotSupportedException(Exception):
    
    def __init__(self, langStr: str) -> None:
        super().__init__(f'{langStr} is not a valid language.')


def parseLang(langAsStr: str):    
    for lang in Language:
        if lang.isLanguage(langAsStr):
            return lang
    raise LanguageNotSupportedException(langAsStr)


def getLanguageName(isoCode: str):
    isoCode = getLanguageISOCode(isoCode)
    if isoCode in LANGUAGES.keys():
        return LANGUAGES[isoCode]
    return isoCode


def getLanguageISOCode(language: str) -> str:
    if isIsoLang(language):
        return language
    
    for key in LANGUAGES.keys():
        value = LANGUAGES[key]
        if value in [language, language.lower()]:
            return key
    raise LanguageNotSupportedException(language)


_THRESHOLD = 0.1
DEFAULT_DETECTION = (Language.ENGLISH.getISO(), 0.0)


async def _detectLangWTranslator(sentence: str, translator: Translator):
    try:
        detected = await translator.detect(sentence)
        return (detected.lang, detected.confidence) if detected.confidence >= _THRESHOLD else DEFAULT_DETECTION
    except:
        return DEFAULT_DETECTION
    

async def _detectLangStr(sentence: str):
    '''Returns a tuple (*detected language*, *confidence*).'''
    async with Translator() as translator:
        return await _detectLangWTranslator(sentence, translator)


async def _detectLangList(sentences: list[str]):
    '''It detects languages of a list of strings. For each string, it returns a tuple with
        (*detectedLang*, *confidence*)
    The list maintains order.
    '''
    async with Translator() as translator:
        detectedLangs: list[tuple[str, float]] = []
        for sent in sentences:
            detectedLangs.append(await _detectLangWTranslator(sent, translator))
        return detectedLangs
    

async def detectLang(texts: str | list[str]):
    if isinstance(texts, str):
        return await _detectLangStr(texts)
    return await _detectLangList(texts)
    

async def _translateStrNoSrcLang(text: str, destLang: str):
    async with Translator() as trlt:
        try:
            return (await trlt.translate(text, dest=destLang)).text
        except:
            return text
        
    
CONF_THRESHOLD = 0.7
async def _translateStrSourceLang(text: str, sourceLang: str, confidence: float, destLang: str):
    if confidence < CONF_THRESHOLD:
        return text
    
    async with Translator() as trlt:
        try:
            return (await trlt.translate(text, src=sourceLang, dest=destLang)).text
        except:
            return text
            

async def _translateStr(text: str, destLang: str, sourceLang: tuple[str, float] | None = None):
    if sourceLang is None:
        return _translateStrNoSrcLang(text, destLang)
    else:
        return _translateStrSourceLang(text, sourceLang[0], sourceLang[1], destLang)


def _divideInParts(collection: list, size: int = 100) -> list[list]:
    numParts = math.ceil(len(collection) / size)
    return [
        collection[size * i: size * (i + 1)] for i in range(numParts)
    ]


async def _translateListNoSrcLangs(texts: list[str], destLang: str):
    try:
        async with Translator() as trlt:
            return (await trlt.translate(texts, destLang)).text
    except:    
        translations = []
        for text in texts:
            translation = await _translateStr(text, destLang)
            translations.append(translation)
        return translations
    

async def _translateListWSrcLangs(texts: list[str], destLang: str, langs: list[str], conficences: list[float]):
    async with Translator() as trlt:
        translations = []
        for text, srcLang, confidence in zip(texts, langs, conficences):
            translation: str
            if (confidence < CONF_THRESHOLD) or (srcLang == destLang): translation = text
            else: 
                try:
                    translation = (await trlt.translate(text, src=srcLang, dest=destLang)).text
                except Exception as e:
                    translation = trlt.translate(text, dest=destLang)
            translations.append(translation)
        return translations


async def _translateList(texts: list[str], destLang: str, langDetections: list[str] | None = None, confidences: list[float] | None = None):
    if langDetections is None or confidences is None:
        return await _translateListNoSrcLangs(texts, destLang)
    return await _translateListWSrcLangs(texts, destLang, langDetections, confidences)


async def _translateCorpus(texts: list[str], destLang: str, langDetections: list[str] | None = None, confidences: list[float] | None = None):
    return _translateList(texts, destLang, langDetections, confidences)


async def translate(texts: str | list[str], destLang: str, langDetections: str | list[str] | None = None, confidences: float | list[float] | None = None):
    if isinstance(texts, str): 
        texts = [texts]
    if isinstance(langDetections, str):
        langDetections = [langDetections]
    if isinstance(confidences, float):
        confidences = [confidences]
    return await _translateList(texts, destLang, langDetections, confidences)


def isIsoLang(lang: str):
    return lang in LANGUAGES.keys()