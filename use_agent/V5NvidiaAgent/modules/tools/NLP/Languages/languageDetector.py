import pandas as pd
import asyncio
import googletrans

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.Languages.stringData.languageDetectorData import DESCRIPTION, INPUT_FORMAT, DICT, COLUMNS, APPEND_FULL_LANG_NAME, OUTPUT_TYPE
from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import detectLang, getLanguageName


class LanguageDetector(KeysBasedInputTool):
    KEYS = [DICT_LIKE, COLUMN_NAMES, APPEND_FULL_NAME] = [DICT, COLUMNS, APPEND_FULL_LANG_NAME]

    name = 'Language Detector'
    description = DESCRIPTION
    inputFormat = INPUT_FORMAT
    outputType = OUTPUT_TYPE

    @classmethod
    def isAlreadyDetected(cls, dictionaryLike: any, columns: list[str]) -> dict[str, bool]:
        try:
            asDf = pd.DataFrame(dictionaryLike)
            return _languagesAlreadyDetected(asDf, columns)
        except:
            raise ValueError(f'The object {dictionaryLike} is not valid.')

    @classmethod
    def getLangISOKey(cls, column: str) -> str:
        return _getLangCol(column)
    
    @classmethod
    def getLangConfidenceKey(cls, column: str) -> str:
        return _getLangConfidenceCol(column)
    
    @classmethod
    def getFullLangNameCol(cls, column: str) -> str:
        return _getFullNameLangCol(column)

    @classmethod
    def detectLanguages(cls, df: pd.DataFrame, columns: list[str], appendFullName: bool = False) -> pd.DataFrame:
        newDF = _detectAndAppend(df, columns)
        if appendFullName: 
            newDF = _appendFullLangNames(newDF, columns)
        return newDF

    @classmethod
    def detectLanguagesNotAppended(cls, texts: list[str]) -> list[str]:
        '''
        Devuelve SOLO una lista con los ISO 639 de los textos en el mismo orden.
        '''
        key = 'key'
        df = pd.DataFrame({key: texts})
        return cls.detectLanguages(df, [key])[cls.getLangISOKey(key)].to_list()

    @classmethod
    def classifyByLanguage(cls, texts: list[str] | None = None, detectedLanguages: list[str] | None = None) -> dict[str, list[int]]:
        '''
        Dada una lista de textos, devuelve (o no, si detectedLanguages no es None) un diccionario
        cuyas claves son idiomas (ISO 639) y cuyos valores son listas de los índices correspondientes a cada idioma.
        '''
        if detectedLanguages is None and texts is None:
            raise Exception()

        if detectedLanguages is None:
            detectedLanguages = cls.detectLanguagesNotAppended(texts)

        detectedLanguages = pd.Series(detectedLanguages)
        groups = {}
        for lang in detectedLanguages.unique():
            indexes = detectedLanguages[detectedLanguages == lang].index.to_list()
            groups[lang] = indexes
        return groups
    
    def exec(self, input) -> list[dict]:
        parsedInput = LanguageDetector._parseInput(input)
        dictionaryLike = LanguageDetector._convertToDataFrame(parsedInput[LanguageDetector.DICT_LIKE])
        columns = parsedInput[LanguageDetector.COLUMN_NAMES]
        append = parsedInput[LanguageDetector.APPEND_FULL_NAME]
        return LanguageDetector.detectLanguages(dictionaryLike, columns, append)


def _detectLanguages(data: list[str]) -> list[tuple[str, float]]:
    detections = asyncio.run(detectLang(data))
    return detections


def _detectAndAppend(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    dfCopy = df.copy()
    
    areAlreadyDetected = _languagesAlreadyDetected(dfCopy, columns)
    
    for col in columns:
        if not areAlreadyDetected[col]:
            langKey = LanguageDetector.getLangISOKey(col)
            confKey = LanguageDetector.getLangConfidenceKey(col)
            
            if langKey in set(dfCopy.columns):
                raise ValueError(f'{langKey} is already a column in the dataframe.')
            detections = _detectLanguages(list(dfCopy[col]))
            dfCopy[langKey] = [lang for lang, _ in detections]
            dfCopy[confKey] = [conf for _, conf in detections]
    return dfCopy


def _getLangCol(column: str, suffix: str = '::languages') -> str:
    return f'{column}{suffix}'


def _getLangConfidenceCol(column: str, suffix: str = '::confidence') -> str:
    return f'{LanguageDetector.getLangISOKey(column)}{suffix}'


def _getFullNameLangCol(column: str, suffix: str='::full_name') -> str:
    return f'{LanguageDetector.getLangISOKey(column)}{suffix}'


def _languagesAlreadyDetected(df: pd.DataFrame, columns: list[str]) -> dict[str, bool]:
    '''\
    Supongamos que se tiene el idioma de una columna **col** si:
    - Existe la columna **col::languages**.
    - Para cada elemento de **col::languages**, dicho elemento es una clave (ISO 639) del diccionario **googletrans.LANGUAGES**.
    '''
    areColumnLangsDetected: dict[str, bool] = {}

    for col in columns:
        areColumnLangsDetected[col] = _isLangDetected(df, col)
    
    return areColumnLangsDetected


def _isLangDetected(df: pd.DataFrame, column: str) -> bool:
    key = LanguageDetector.getLangISOKey(column)

    if not key in df.columns:
        return False
    
    ISO_639_CODES = set(googletrans.LANGUAGES.keys())
    detectedLangs = set() # * Para mejorar la eficiencia; si está previamente detectado en detectedLangs, no hace falta mirar los códigos ISO 639 (en columnas largas y con mucha repetición de idiomas debería mejorar bastante). 

    for elem in df[key]:
        if elem not in detectedLangs:
            if elem not in ISO_639_CODES:
                return False
            else:
                detectedLangs.add(elem)
    return True


def _appendFullLangNames(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    dfCopy = pd.DataFrame(df)
    notDetectedCols = [col for col in columns if not _isLangDetected(dfCopy, col)]
    dfCopy = _detectAndAppend(dfCopy, notDetectedCols)

    for col in columns:
        langColumn = LanguageDetector.getLangISOKey(col)
        langFullNameColumn = LanguageDetector.getFullLangNameCol(col)
        dfCopy[langFullNameColumn] = [getLanguageName(elem) for elem in dfCopy[langColumn]]
    return dfCopy