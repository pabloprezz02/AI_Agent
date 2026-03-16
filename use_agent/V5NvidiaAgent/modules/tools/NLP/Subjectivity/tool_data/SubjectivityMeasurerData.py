import json
import pandas as pd


def getNumericMeasureKey(column: str):
    return f'{column}::numerical_subjectivity'

def getCategoricMeasureKey(column: str):
    return f'{column}::subjectivity_category'


TOOL_KEYS = [
    DATAFRAME,
    COLUMNS,
    INCLUDE_CATEGORIES
] = ['dataframe', 'columns', 'include_categories']

TOOL_EXAMPLE = {
    DATAFRAME: {
        'answer': ['Chocolate ice cream is the best dessert in the world', 
                   'Water boils at 100 degrees Celsius at sea level.'
        ]
    },
    COLUMNS: ['answer'],
    INCLUDE_CATEGORIES: True
}

NAME = 'DataFrame Subjectivity Measurer'
DESCRIPTION = f'''\
Use this tool if you want to measure subjectivity in a DataFrame (or any object convertible to DataFrame) columns.
For a column "col", it will:
    - Append a new column "{getNumericMeasureKey("col")}" by default. It contains numerical subjectivity measure (between 0 and 1) for every text in "col".
    - If "{INCLUDE_CATEGORIES}" is True, it will also append a new column "{getCategoricMeasureKey("col")}" with the subjectivity category (subjective or objective).

If you are asked for speed, don't translate the input data to English. In any other case, translate it you are able, because it will increase precission.
'''
INPUT_FORMAT = f'''\
A JSON object that contains:
    
    - The DataFrame or DataFrame-like object. Marked as "{DATAFRAME}".
    - A list of the columns where to perform subjectivity measure. Marked as "{COLUMNS}".
    - A boolean that indicates if the tool should include categories. Marked as "{INCLUDE_CATEGORIES}".

[FORMAT]
```json
{{
    "{DATAFRAME}": DataFrame | object,
    "{COLUMNS}": list[str],
    "{INCLUDE_CATEGORIES}": bool
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps(TOOL_EXAMPLE, indent=2)}
```
[/EXAMPLE]
'''

TOOL_OUTPUT_TYPE = str(pd.DataFrame)