from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.WordCount.word_count_metrics import getAllMetrics
import json
import pandas as pd

class WordCountAnalyzer(KeysBasedInputTool):

    KEYS = [DICTIONARY, COLUMNS] = ['dataframe', 'columns']

    name = 'Word Count Analyzer'
    description = '''Use this tool if you want to perform any of (or all) operations on certain columns of a DataFrame or an object convertible to DataFrame: 

    - Get the total word count.
    - Get average word count.
    - Get the total number of different words.
    - Get average different words count.
    - Get lexical diversity (different words / total words).

It will perform the three operations, since calculating the three operations at the same time is as efficient as each operation on its own.
'''
    inputFormat = f'''\
A JSON object that contains these fields:

    - A DataFrame that contains the columns on which calculations will be made. Marked as "{DICTIONARY}".
    - A list of the columns (if only interested in one, a list containing only this column) on which calculations will be made. Marked as "{COLUMNS}".

[FORMAT]
```json
{{
    "{DICTIONARY}": dictionary-like,
    "{COLUMNS}": list[str]
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DICTIONARY: [
        {"name": "Pablo", "answer1": "It was going nowhere.", "answer2": "He just wanted to go home."}, 
        {"name": "Francisco", "answer1": "We really wanted that gift.", "answer2": "I wish he can deal with it."}
    ],
    COLUMNS: ["answer1", "answer2"]
}, indent=2)}
```
[/EXAMPLE]
'''
    outputType = str(dict[str, dict])
    
    def exec(self, input):
        parsedInput = WordCountAnalyzer._parseInput(input)
        
        dictionary = WordCountAnalyzer._convertToDataFrame(parsedInput[WordCountAnalyzer.DICTIONARY])
        columns = parsedInput[WordCountAnalyzer.COLUMNS]

        metrics = _getMetrics(pd.DataFrame(dictionary), columns)
        return metrics


def _getMetrics(data: pd.DataFrame, columns: list[str]) -> dict[str, dict]:
    return {_getKey(column): getAllMetrics(data[column]) for column in columns}


def _getKey(column: str, suffix: str = '::word_count_metrics'):
    return f'{column}{suffix}'