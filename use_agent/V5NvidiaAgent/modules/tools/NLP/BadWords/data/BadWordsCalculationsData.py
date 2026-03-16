import pandas as pd
import json
from enum import Enum

from V5NvidiaAgent.modules.tools.NLP.BadWords.bwDetector import BadWordDetector as bwd


def _appendBadWords(dictLike: any, columns: list[str]) -> pd.DataFrame:
    df = pd.DataFrame(dictLike)
    badWords = bwd.detectBadWords(df, columns)
    return badWords


def _getAverageBadWords(dictLike: any, columns: list[str]) -> pd.DataFrame:
    badWords = _appendBadWords(dictLike, columns)
    averageBadWords = pd.DataFrame()
    for column in columns:
        key = bwd.getKey(column)
        columnBWs = badWords[key].tolist()
        averageBadWords[column] = [_getColumnBWCount(columnBWs) / len(columnBWs)] 
    return averageBadWords


def _getMostCommonBadWords(dictLike: any, columns: list[str], numWords: int = 10) -> pd.DataFrame:
    badWords = _appendBadWords(dictLike, columns)
    mostCommonBWS = pd.DataFrame()
    for column in columns:
        key = bwd.getKey(column)
        columnBWs = badWords[key].tolist()
        mostCommonBWS[column] = _getColumnMostCommonBWs(columnBWs, numWords)
    return mostCommonBWS

        
def _getBWCount(badWordsDetected: list[tuple[str, int]]):
    if len(badWordsDetected) == 0: return 0
    return sum([count for _, count in badWordsDetected])


def _getColumnBWCount(bwList: list[list[tuple[str, int]]]):
    return sum([_getBWCount(row) for row in bwList])


def _getColumnMostCommonBWs(bwList: list[list[tuple[str, int]]], numWords: int):
    everyBWCount = {}
    for detectBW in bwList:
        for badWord, count in detectBW:
            if badWord in everyBWCount.keys(): everyBWCount[badWord] += count
            else: everyBWCount[badWord] = count
    asSeries = pd.Series(everyBWCount).sort_values(ascending=False)
    numWords = min(len(asSeries), numWords)
    return [(asSeries.index[i], int(asSeries[i])) for i in range(numWords)]


[TOOL_DICTIONARY, TOOL_COLS, TOOL_CALCULATION, TOOL_NUM_WORDS] = ['dictionary_like', 'columns', 'calculation', 'num_words']

_CT_FUNCTION = 'function'
_CT_NAME = 'name'
_CT_DESC = 'description'
_CT_INPUT_EXAMPLE = 'input_example'
_CT_OUTPUT_EXAMPLE = 'output_example'

class CalculationType(Enum):    
    GET_BAD_WORDS = {
        _CT_NAME: 'GET_BAD_WORDS',
        _CT_DESC: 'to append columns that contain bad words in the requested columns.',
        _CT_FUNCTION: _appendBadWords,
        _CT_INPUT_EXAMPLE: {
            TOOL_DICTIONARY: {
                'name': ['Pablo', 'Almudena', 'Ricardo'],
                'answer': ['Fuck it', 'You are a bitch', 'You motherfucker']
            },
            TOOL_COLS: ['answer'],
            TOOL_CALCULATION: 'GET_BAD_WORDS',
            TOOL_NUM_WORDS: None
        },
        _CT_OUTPUT_EXAMPLE: f'''\
```json
{str(pd.DataFrame({
    'name': ['Pablo', 'Almudena', 'Ricardo'],
    'answer': ['Fuck it', 'You are a bitch', 'You motherfucker'],
    'answer::bad_words': [
        [('fuck', 1)],
        [('bitch', 1)],
        ['motherfucker', 1]]
}))}
```
'''
    }

    GET_AVERAGE_COUNT = {
        _CT_NAME: 'GET_AVERAGE_COUNT',
        _CT_DESC: 'to get the average bad word count from every requested column in the DataFrame.',
        _CT_FUNCTION: _getAverageBadWords,
        _CT_INPUT_EXAMPLE: {
            TOOL_DICTIONARY: {
                'name': ['Pablo', 'Almudena', 'Ricardo'],
                'answer': ['Fuck it, asshole', 'You are a bitch and a cunt', 'You motherfucker']
            },
            TOOL_COLS: ['answer'],
            TOOL_CALCULATION: 'GET_AVERAGE_COUNT',
            TOOL_NUM_WORDS: None
        },
        _CT_OUTPUT_EXAMPLE: f'''\
```json
{str(pd.DataFrame({
    'answer': [(2 + 2 + 1) / 3]
}))}
```
'''
    }

    GET_MOST_FREQUENT = {
        _CT_NAME: 'GET_MOST_FREQUENT',
        _CT_DESC: 'to get the most frequent bad words from each requested column (by default, the 10 most frequent).',
        _CT_FUNCTION: _getMostCommonBadWords,
        _CT_INPUT_EXAMPLE: {
            TOOL_DICTIONARY: {
                'name': ['Pablo', 'Almudena', 'Ricardo'],
                'answer': ['Fuck it, asshole', 'Go fuck yourself', 'You motherfucker']
            },
            TOOL_COLS: ['answer'],
            TOOL_CALCULATION: 'GET_MOST_FREQUENT',
            TOOL_NUM_WORDS: 3
        },
        _CT_OUTPUT_EXAMPLE: f'''\
{str(pd.DataFrame({
    "answer": [
        ('fuck', 2),
        ('asshole', 1),
        ('motherfucker', 1)
    ]
}))}
'''
    }

    @classmethod
    def parse(cls, strCalculation: str):
        for calcType in cls:
            if calcType.value[_CT_NAME].lower() == strCalculation.lower():
                return calcType
        raise ValueError(f'{strCalculation} is not a valid CalculationType.')
    
    def execute(self, dictLike: any, columns: list[str], numWords: int | None) -> pd.DataFrame:
        if self == CalculationType.GET_BAD_WORDS:
            return CalculationType.GET_BAD_WORDS.value[_CT_FUNCTION](dictLike, columns)
        if self == CalculationType.GET_AVERAGE_COUNT:
            return CalculationType.GET_AVERAGE_COUNT.value[_CT_FUNCTION](dictLike, columns)
        if self == CalculationType.GET_MOST_FREQUENT:
            return CalculationType.GET_MOST_FREQUENT.value[_CT_FUNCTION](dictLike, columns, numWords)
        return dictLike

    def getExamples(self):
        return f'''
[/{self.value[_CT_NAME]}]

[INPUT EXAMPLE]
```json
{json.dumps(self.value[_CT_INPUT_EXAMPLE], indent=2)}
```
[/INPUT EXAMPLE]

[OUTPUT EXAMPLE]
{self.value[_CT_OUTPUT_EXAMPLE]}
[/OUTPUT EXAMPLE]

[/{self.value[_CT_NAME]}]
'''


TOOL_NAME = 'Bad Words Calculator'
TOOL_DESCRIPTION = f'''\
Use this tool if you want to perform one of these operations in a DataFrame or an object convertible to DataFrame:
    
    - Get bad words from some columns and their count. For every requested column "c", it will append a new column, \
"c::bad_words". If there are bad words detected, "c::bad_words" will contain a list of tuples ('word', 'count') where \
'word' is a bad word and 'count' is the count. Otherwise, it will contain an empty list.

    - Get the average number of bad words in some columns. In this case, it will return a dictionary whose keys \
are the requested columns and its values are the average bad words.

    - Get the most frequent bad words from some columns. A dictionary that, for every requested column, "c", contains \
a pair <key, value> where key is "c" and value is a list of the most frequent bad words.

If you can preprocess/normalize text, normalize this tool input. As a result, detections will be more accurate.
'''

TOOL_INPUT_FORMAT = f'''\
A JSON object that contains these fields:

    - The DataFrame object. Marked as "{TOOL_DICTIONARY}".
    - A list of columns where you want to perform the operation. Marked as "{TOOL_COLS}".
    - The operation type, marked as "{TOOL_CALCULATION}". It is...
        · "{CalculationType.GET_BAD_WORDS.value[_CT_NAME]}": {CalculationType.GET_BAD_WORDS.value[_CT_DESC]}
        · "{CalculationType.GET_AVERAGE_COUNT.value[_CT_NAME]}": {CalculationType.GET_AVERAGE_COUNT.value[_CT_DESC]}
        · "{CalculationType.GET_MOST_FREQUENT.value[_CT_NAME]}": {CalculationType.GET_MOST_FREQUENT.value[_CT_DESC]}

    - If you want the most frequent words, the number of them you want. In any other case, {json.dumps(None)}. Marked as "{TOOL_NUM_WORDS}".

[FORMAT]
```json
{{
    "{TOOL_DICTIONARY}": pd.DataFrame,
    "{TOOL_COLS}": list[str],
    "{TOOL_CALCULATION}": str,
    "{TOOL_NUM_WORDS}": int | {json.dumps(None)}
}}
```
[/FORMAT]

[EXAMPLES]
{''.join([calculation.getExamples() for calculation in CalculationType])}
[/EXAMPLES]
'''

TOOL_OUTPUT_TYPE = str(pd.DataFrame)