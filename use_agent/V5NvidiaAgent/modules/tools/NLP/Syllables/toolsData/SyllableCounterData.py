import pandas as pd
import json
from enum import Enum
from abc import ABC, abstractmethod


#### * FUNCIONES


def getKey(column: str, suffix: str = 'syllable_count'):
    return f'{column}::{suffix}'


#### * DATOS DE LA HERRAMIENTA

TOOL_KEYS = [
    TOOL_DATAFRAME,
    TOOL_COLUMNS
] = ['dataframe', 'columns']


_TOOL_EXAMPLE = json.dumps({
    TOOL_DATAFRAME: {
        'name': ['Pablo', 'Lucia'],
        'answer': ['I would try to do it', 'That is obviously false']
    },
    TOOL_COLUMNS: ['answer']    
}, indent=2)


TOOL_NAME = 'DataFrame Syllable Counter'

TOOL_DESCRIPTION = f'''\
Use this tool if you want to count syllables or to calculate readability of textual columns from a DataFrame or DataFrame-like object.
It returns a DataFrame where, for every requested column "col", there is:
    - A column with the syllables count. Named "col::syllables".
    - A column with the readability according to Flesch. Named "col::readability". The higher this value is, the easier is to read the text.
For columns to count syllables, if language detection is already done, this tool will be faster.
This tool is more accurate if text is in English. If you are asked to priorize speed, don't translate its input, but if you are asked to priorize accuracy or precission, try to translate them (if possible).
'''
TOOL_INPUT_FORMAT = f'''\
A JSON object that contains these fields:

    - The DataFrame or convertible object. Marked as "{TOOL_DATAFRAME}".
    - The columns where you from which you want to count syllables. Marked as "{TOOL_COLUMNS}".

[FORMAT]
```json
{{
    "{TOOL_DATAFRAME}": DataFrame,
    "{TOOL_COLUMNS}": list[str]
}}
```
[/FORMAT]

[EXAMPLE]
{_TOOL_EXAMPLE}
[/EXAMPLE]
'''
TOOL_OUTPUT_TYPE = str(pd.DataFrame)


#### * OPERACIONES DISPONIBLES
