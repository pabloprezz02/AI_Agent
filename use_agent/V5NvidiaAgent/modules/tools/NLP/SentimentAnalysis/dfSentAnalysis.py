import json
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.SentimentAnalysis.analyzeSentiment import *

class DF_Like_SentimentAnalyzer(KeysBasedInputTool):

    KEYS = [DICTIONARY_LIKE, COLUMN, INCLUDE_MEASURE] = ['dataframe', 'column', 'include_measure']

    name = "DataFrame Sentiment Analyzer"

    description = f'''\
Use if to analyze sentiment of a column from a DataFrame or any object that can be converted to DataFrame. For the asked column, "c", it will:
    - Append a new column "{getCategoryKey('c')}" that contains the sentiment category (neutral, positive or negative) of every text from "c".
    - If "{INCLUDE_MEASURE}" is true, also a column "{getMeasureKey('c')}" with the numerical sentiment. The closer to -1 it is, the more negative. The closer to 1, the more positive.
If the data to analyze is in English, tool's accuracy is higher. So, when asked for precission and not speed, translate input to English if possible.
'''
    
    inputFormat = (f'''\
A JSON object containing this elements:

    - A DataFrame. Marked as "{DICTIONARY_LIKE}".
    - The column on which the sentiment analysis will be made. Marked as "{COLUMN}".
    - Boolean that, if true, the system will append the numerical sentiment. Place {True} only if you are asked to include it. Marked as "{INCLUDE_MEASURE}". 

[FORMAT]
```json
{{
    "{DICTIONARY_LIKE}": pd.DataFrame,
    "{COLUMN}": str,
    "{INCLUDE_MEASURE}": bool
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DICTIONARY_LIKE: [
        {"name": "Fernando", "answer": "I do not like this at all."}, 
        {"name": "Alonso", "answer": "I love this stuff."}
    ],
    COLUMN: "answer",
    INCLUDE_MEASURE: True
}, indent=2)}
```
[/EXAMPLE]
''')
    outputType = str(pd.DataFrame | str)

    @classmethod
    def getSentCategoryColumn(cls, col: str):
        return getCategoryKey(col)
    
    @classmethod
    def getSentMeasureColumn(cls, col: str):
        return getMeasureKey(col)

    @classmethod
    def analyzeNotAppend(cls, texts: list[str], numerical: bool = True) -> list[str | float]:
        key = "key"
        df = pd.DataFrame({key: texts})
        analyzed = cls.analyze(df, key, numerical)
        if numerical: return analyzed[cls.getSentMeasureColumn(key)].to_list()
        else: return analyzed[cls.getSentCategoryColumn(key)].to_list()

    @classmethod
    def float2cat(cls, sentMeasure: float, includeNeutrals: bool = True):
        return categorize(sentMeasure, includeNeutrals) 

    @classmethod
    def analyze(cls, dictionaryLike, column, includeMeasure: bool):
        return analyzeAndAppend(dictionaryLike, column, includeMeasure=includeMeasure)

    def exec(self, input):
        parsedInput = DF_Like_SentimentAnalyzer._parseInput(input)
        dictLike = DF_Like_SentimentAnalyzer._convertToDataFrame(parsedInput[DF_Like_SentimentAnalyzer.DICTIONARY_LIKE])
        column = parsedInput[DF_Like_SentimentAnalyzer.COLUMN]
        includeMeasure = parsedInput[DF_Like_SentimentAnalyzer.INCLUDE_MEASURE]
        return DF_Like_SentimentAnalyzer.analyze(dictLike, column, includeMeasure=includeMeasure)