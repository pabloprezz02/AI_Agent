import nltk
import re
import spacy

from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.Normalizer.tool_data import DF_TextNormalizerData as tnd
from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import getLanguageISOCode, getLanguageName
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector

nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('wordnet')
nltk.download('omw-1.4')
nltk.download('stopwords')
nltk.download('averaged_perceptron_tagger')
nltk.download('averaged_perceptron_tagger_eng')
nltk.download('universal_tagset')


UNIVERSAL_TAGSET = [
    'ADJ',      'ADV',      'INTJ',
    'NOUN',     'PROPN',    'VERB',
    'ADP',      'AUX',      'CCONJ',
    'DET',      'NUM',      'PART',
    'PRON',     'SCONJ',    'PUNCT',
    'SYM',      'X'
]

SPACY_MODELS = {
    'en': 'en_core_web_sm',
    'es': 'es_core_news_sm',
    'fr': 'fr_core_news_sm',
    'de': 'de_core_news_sm',
}


def toLower(text: str):
    return text.lower()


def removeUnwantedChars(text: str):
    REGEX = [
        r'\n', r'\'', r'\"', r'\d+', r'http:\S+', r'www\.\S+'
    ]
    cleanText = text
    for regex in REGEX:
        cleanText = re.sub(regex, '', cleanText)
    return cleanText


def _spacyPOS(texts: list[str], model: str) -> list[list[tuple[str, str]]]:
    nlp = spacy.load(model)
    tags = []
    for text in texts:
        doc = nlp(text)
        tags.append([(token.text, token.pos_) for token in doc])
    return tags


def _nltkPOS(texts: list[str], lang: str) -> list[list[tuple[str, str]]]:
    try:
        return [pos_tag(word_tokenize(text), tagset='universal', lang=lang) for text in texts]
    except:
        return [pos_tag(word_tokenize(text), tagset='universal') for text in texts]


def postTagging(texts: str | list[str], lang: str) -> list[list[tuple[str, str]]]:
    if isinstance(texts, str): texts = [texts]

    iso639Code = getLanguageISOCode(lang)
    if iso639Code in SPACY_MODELS.keys():
        return _spacyPOS(texts, SPACY_MODELS[iso639Code])
    else:
        return _nltkPOS(texts, iso639Code)


def _parseTag(tag: str):
    if tag in ['NOUN', 'PROPN']:
        return 'n'
    elif tag in ['VERB']:
        return 'v'
    elif tag in ['ADV']:
        return 'r'
    elif tag in 'ADJ':
        return 'a'
    return None


def _nltk_lemmatize(texts: list[str], lang: str) -> list[list[tuple[str, str]]]:
    taggedTexts = _nltkPOS(texts, lang)
    lemmatizedTexts = []
    lemmatizer = WordNetLemmatizer()
    for taggedText in taggedTexts:
        lemmatizedText = []
        for word, tag in taggedText:
            parsedTag = _parseTag(tag)
            lemmatizedWord: str
            if parsedTag is not None:
                lemmatizedWord = lemmatizer.lemmatize(word, parsedTag)
            else: 
                lemmatizedWord = lemmatizer.lemmatize(word)
            lemmatizedText.append((lemmatizedWord, tag))
        lemmatizedTexts.append(lemmatizedText)
    return lemmatizedTexts


def _spacy_lemmatize(texts: list[str], lang: str) -> list[list[str, str]]:
    isoCode = getLanguageISOCode(lang)
    nlp = spacy.load(SPACY_MODELS[isoCode])
    lemmas = []
    for text in texts:
        doc = nlp(text)
        lemmas.append([(token.lemma_, token.pos_) for token in doc])
    return lemmas


def lemmatize(texts: list[str] | str, lang: str) -> list[list[tuple[str, str]]]:
    if isinstance(texts, str): texts = [texts]
    isoCode = getLanguageISOCode(lang)
    if isoCode in SPACY_MODELS.keys(): return _spacy_lemmatize(texts, isoCode)
    else: return _nltk_lemmatize(texts, lang)


def _tokenizeNoTags(taggedText: list[tuple[str, str]], admittedTags: list[str]) -> list[str]:
    tokenizedText = []
    for text, pos in taggedText:
        if pos in admittedTags:
            tokenizedText.append(text)
    return tokenizedText

# * Aunque se repite código, la otra opción era comprobar para cada palabra si había que añadirla con su POS Tag (mucho menos eficiente).

def _tokenizeWithTags(taggedText: list[tuple[str, str]], admittedTags: list[str]) -> list[tuple[str, str]]:
    tokenizedText = []
    for text, pos in taggedText:
        if pos in admittedTags:
            tokenizedText.append((text, pos))
    return tokenizedText


def tokenize(taggedText: list[tuple[str, str]], admittedTags: list[str], includeTags: bool = False):
    if includeTags:
        return _tokenizeWithTags(taggedText, admittedTags)
    else:
        return _tokenizeNoTags(taggedText, admittedTags)
    

def tokenizeMultipleTexts(taggedTexts: list[list[tuple[str, str]]], admittedTags: list[str], includeTags: bool = False):
    return [
        tokenize(text, admittedTags, includeTags) for text in taggedTexts
    ]


def removeStopWords(texts: list[str], language: str):
    languageName = getLanguageName(language)
    thisStopWords = []
    try:
        thisStopWords = stopwords.words(languageName)
        textsWords = [word_tokenize(text) for text in texts]
        return [
            ' '.join([word for word in textsWords if word not in thisStopWords])
        ]
    except:
        return texts
    

def normalizeTexts(texts: str | list[str], admittedTags: list[str] = ['ADJ', 'ADV', 'NOUN', 'PROPN', 'VERB'], remStopWords: bool = False, language: str = 'english'):
    if isinstance(texts, str): texts = [texts]
    language = getLanguageISOCode(language)
    lowerTexts = [text.lower() for text in texts]
    formattedTexts = [removeUnwantedChars(text) for text in lowerTexts]
    lemmatizedTexts = lemmatize(formattedTexts, language)
    tokenizedTexts = tokenizeMultipleTexts(lemmatizedTexts, admittedTags, False)
    tokenizedTexts = [' '.join(text) for text in tokenizedTexts]
    if remStopWords:
        normalizedTexts = removeStopWords(tokenizedTexts, language)
    else:
        normalizedTexts = tokenizedTexts
    return normalizedTexts


class DF_TextNormalizer(KeysBasedInputTool):
    _DEFAULT_POS_TAGS = ['ADJ', 'ADV', 'NOUN', 'PROPN', 'VERB']

    KEYS = [DATAFRAME, COLUMNS] = [tnd.DATAFRAME, tnd.COLUMNS]
    COLUMNS_KEYS = [COL_NAME, ADMITTED_TAGS, REM_SW] = [tnd.COLUMN_NAME, tnd.ADMITTED_POS_TAGS, tnd.REM_STOP_WORDS]

    name = tnd.NAME
    description = tnd.DESCRIPTION
    inputFormat = tnd.TOOL_INPUT
    outputType = tnd.OUTPUT_TYPE

    @classmethod
    def getDefaultColumnInformation(cls, column: str) -> dict:
        return {
            cls.COL_NAME: column,
            cls.ADMITTED_TAGS: cls._DEFAULT_POS_TAGS,
            cls.REM_SW: True
        }

    @classmethod
    def getKey(cls, column: str) -> str:
        return tnd.getKey(column)

    @classmethod
    def _areValidColumns(cls, columns: list):
        for column in columns:
            if isinstance(column, dict):
                return (
                    set(column.keys()) == set(cls.COLUMNS_KEYS) and
                    isinstance(column[cls.COL_NAME], str) and
                    isinstance(column[cls.ADMITTED_TAGS], list) and
                    isinstance(column[cls.REM_SW], bool)
                )
        return False
    
    @classmethod
    def isAlreadyNormalized(cls, df: pd.DataFrame, column: str) -> bool:
        key = cls.getKey(column)
        if key not in df.columns:
            return False
        for elem in df[key]:
            if not isinstance(elem, str): return False
        return True
    
    @classmethod
    def normalizeTextsSameLang(cls, texts: list[str], lang: str, admittedTags: list[str] = _DEFAULT_POS_TAGS, remStopWords: bool = False):
        return normalizeTexts(texts, admittedTags, remStopWords, lang)
    
    @classmethod
    def normalizeTextsDifLang(cls, texts: list[str], langColumn: list[str] | None = None, admittedTags: list[str] = _DEFAULT_POS_TAGS, remStopWords: bool = False):
        classifiedLangs = LanguageDetector.classifyByLanguage(texts, langColumn)
        normalizedTexts = [''] * len(texts)
        for lang in classifiedLangs.keys():
            indexes = classifiedLangs[lang]
            langTexts = [texts[i] for i in indexes]
            normalizedLangTexts = cls.normalizeTextsSameLang(langTexts, lang, admittedTags, remStopWords)
            for i in range(len(normalizedLangTexts)):
                index = indexes[i]
                normalizedTexts[index] = normalizedLangTexts[i]
        return normalizedTexts
    
    @classmethod
    def normalizeDF(cls, df: pd.DataFrame, columnsInfo: list[dict]):
        colNames = [colInfo[cls.COL_NAME] for colInfo in columnsInfo]
        df = pd.DataFrame(df)
        dfCopy = LanguageDetector.detectLanguages(df, colNames)
        for col in columnsInfo:
            if not cls.isAlreadyNormalized(df, col[cls.COL_NAME]):
                colName = col[cls.COL_NAME]
                key = cls.getKey(colName)
                remStopWords = col[cls.REM_SW]
                admittedTags = col[cls.ADMITTED_TAGS]
                languageCol = dfCopy[LanguageDetector.getLangISOKey(colName)].to_list()
                texts = df[colName].to_list()
                df[key] = cls.normalizeTextsDifLang(texts, languageCol, admittedTags, remStopWords)
        return df
    
    def exec(self, input):
        parsedInput = DF_TextNormalizer._parseInput(input)
        df = DF_TextNormalizer._convertToDataFrame(parsedInput[DF_TextNormalizer.DATAFRAME])
        columns = parsedInput[DF_TextNormalizer.COLUMNS]
        if DF_TextNormalizer._areValidColumns(columns):
            return DF_TextNormalizer.normalizeDF(df, columns)
        return "Could not perform normalization"