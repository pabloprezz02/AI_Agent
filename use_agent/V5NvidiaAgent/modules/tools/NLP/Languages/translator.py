import json
import asyncio
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import translate, getLanguageISOCode
import V5NvidiaAgent.modules.tools.NLP.Languages.stringData.translatorData as td
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector as ld

class DFTranslator(KeysBasedInputTool):

    KEYS = [DICT_LIKE, COLUMNS] = [td.TOOL_DICTLIKE, td.TOOL_COLS]
    name = td.TOOL_NAME
    description = td.TOOL_DESCRIPTION
    inputFormat = td.TOOL_INPUT_FORMAT
    outputType = td.TOOL_OUTPUT_TYPE

    @classmethod
    def getKey(cls, column: str, lang: str) -> str:
        return f'{column}::translation::{lang}'
    
    @classmethod
    def isAlreadyTranslated(cls, df: pd.DataFrame, column: str, lang: str) -> bool:
        key = cls.getKey(column, lang)
        if key not in df.columns:
            return False
        for elem in df[key]:
            if not isinstance(elem, str):
                return False
        return True

    @classmethod
    def translate(cls, dictLike: any, columns: dict[str, str]):
        df = pd.DataFrame(dictLike)
        dfCopy = ld.detectLanguages(df, list(columns.keys()), False)
        for column in columns.keys():
            langs = columns[column]
            if not isinstance(langs, list): langs = [langs]
            for lang in langs:
                key = cls.getKey(column, lang)
                if not cls.isAlreadyTranslated(df, column, lang):
                    asList = df[column].tolist()
                    detections = dfCopy[ld.getLangISOKey(column)].to_list()
                    confidences = dfCopy[ld.getLangConfidenceKey(column)].to_list()
                    df[key] = Translator.translate(asList, lang, detections, confidences)
        return df
    
    @classmethod
    def translateNotAppend(cls, texts: list[str], destLang: str) -> list:
        key = 'key'
        translationColumn = cls.getKey(key, destLang)
        df = pd.DataFrame({key: texts})
        return cls.translate(df, {key: destLang})[translationColumn].to_list()
    
    def exec(self, input):
        parsedInput = DFTranslator._parseInput(input)
        dictLike = DFTranslator._convertToDataFrame(parsedInput[DFTranslator.DICT_LIKE])
        columns = parsedInput[DFTranslator.COLUMNS]
        return DFTranslator.translate(dictLike, columns)
            


class Translator(KeysBasedInputTool):

    KEYS = [TEXTS, LANGUAGE] = ['texts', 'language']

    name = 'Translator'
    description = 'Use this tool if you want to translate a list of texts to a given language.'
    inputFormat = f'''\
A JSON object that contains these fields:

    - A list of texts to be translated. Marked as "{TEXTS}".
    - The ISO 639 code of the language to translate texts. Marked as "{LANGUAGE}".

FORMAT
```json
{{
    "{TEXTS}": list[str],
    "{LANGUAGE}": str
}}
```

EXAMPLE
```json
{json.dumps({
    TEXTS: ['Quiero irme de aquí', 'No voy a alcanzarlo'],
    LANGUAGE: 'en'
}, indent=2)}
```
'''
    outputType = f'{str(str)} | {str(list[str])}'

    @classmethod
    def translateText(cls, text: str, lang: str):
        isoCode = getLanguageISOCode(lang)
        return asyncio.run(translate(text, isoCode))


    @classmethod
    def translate(cls, texts: list[str], isoCode: str, langDetections: list[str] | None = None, confidences: list[float] | None = None):
        return asyncio.run(translate(texts, isoCode, langDetections, confidences))
    
    def exec(self, input):
        parsedInput = Translator._parseInput(input)
        return Translator.translate(
            _getList(parsedInput[Translator.TEXTS]),
            parsedInput[Translator.LANGUAGE]
        )
    

def _getList(object):
    if isinstance(object, str):
        asJSON = json.loads(object)
        return _getList(asJSON)
    try:
        asDF = pd.DataFrame(object)
        firstCol = asDF.columns[0]
        return list(asDF[firstCol])
    except Exception as e:
        raise e