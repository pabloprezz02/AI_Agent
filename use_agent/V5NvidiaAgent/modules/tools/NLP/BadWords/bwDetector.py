import json
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.BadWords.badWordDetection import detectBadWords
from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import Language
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector

def getLanguagesList():
    return [lang.getName() for lang in Language]

def getDescription():
    return f'''\
Use this tool if you want to detect bad words or insults from columns of a dictionary-like object in any of this languages: {getLanguagesList()}.
Bad words will be appended in a new column.
'''

class BadWordDetector(KeysBasedInputTool):
    KEYS = [DATA, COLUMNS] = ['dictionary_like', 'columns']

    name = 'Bad word detector'
    description = getDescription()
    inputFormat = f'''\
A JSON object that contains these fields:

    - A dictionary-like object from which columns will be extracted an analyzed. Marked as "{DATA}".
    - The list of columns where you want to detect bad words. Marked as "{COLUMNS}".

FORMAT
```json
{{
    "{DATA}": dictionary-like,
    "{COLUMNS}": list[str]
}}
```

EXAMPLE
```json
{json.dumps({
    DATA: [
        {"name": "Pablo", "answer1": "Holy shit.", "answer2": "He just wanted to go."}, 
        {"name": "Francisco", "answer1": "That is bullshit.", "answer2": "Fuck it."}
    ],
    COLUMNS: ["answer1"]
}, indent=2)}
```
'''
    
    @classmethod
    def getKey(cls, column: str):
        return _getKey(column)
    
    @classmethod
    def badWordsAlreadyDetected(cls, df: pd.DataFrame, column: str):
        return _isAlreadyDetected(df, column)

    @classmethod
    def detectBadWords(cls, df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
        return getBadWords(df, columns)
    
    def exec(self, input):
        parsedInput = BadWordDetector._parseInput(input)
        data = parsedInput[BadWordDetector.DATA]
        columns = parsedInput[BadWordDetector.COLUMNS]
        return BadWordDetector.detectBadWords(pd.DataFrame(data), columns).to_dict(orient='records')
    

def getBadWords(df: pd.DataFrame, columns: list[str]):
    newDF = LanguageDetector.detectLanguages(df, columns)
    df = pd.DataFrame(df)
    for col in columns:
        columnData = newDF[col].to_list()
        if not _isAlreadyDetected(newDF, col):
            translationCol = newDF[LanguageDetector.getLangISOKey(col)].to_list()
            indexesByLang = LanguageDetector.classifyByLanguage(detectedLanguages=translationCol)
            badWords = [[]] * len(columnData)
            for lang in indexesByLang.keys():
                indexes = indexesByLang[lang]
                texts = list(newDF[col].iloc[indexes])
                detections = detectBadWords(texts, lang)
                for i in range(len(indexes)):
                    badWords[indexes[i]] = detections[i]
            df[_getKey(col)] = badWords
    return df


def _isAlreadyDetected(df: pd.DataFrame, column: str):
    key = _getKey(column)
    
    if key not in df.columns:
        return False
    for bwList in df[key]:
        if not isinstance(bwList, list):
            return False
        if not _isBadWordsList(bwList):
            return False
    return True
            

def _isBadWordsList(elements: list):
    if len(elements) == 0:
        return True
    for elem in elements:
        if not (isinstance(elem, tuple) and 
                len(elem) == 2 and
                isinstance(elem[0], str) and isinstance(elem[1], int)):
            return False
    return True


def _classifyByLang(df: pd.DataFrame, column: str) -> dict[str, list[int]]:
    columnLangKey = LanguageDetector.getLangISOKey(column)
    langs = set(df[columnLangKey].values)
    return {lang: list(df[df[columnLangKey] == lang].index) for lang in langs}


def detectLanguages(df: pd.DataFrame, columns: list[str]):
    detector = LanguageDetector()
    return detector.detectLanguages(df, columns)


def _getKey(column: str, suffix: str = '::bad_words'):
    return f'{column}{suffix}'