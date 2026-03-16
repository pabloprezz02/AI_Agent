import pandas as pd
import json

def getKey(column: str) -> str:
    return f'{column}::normalized_text'

KEYS = [DATAFRAME, COLUMNS] = ['dataframe', 'columns']
COLUMN_FIELDS = [COLUMN_NAME, ADMITTED_POS_TAGS, REM_STOP_WORDS] = [
    'column_name', 'admitted_pos_tags', 'remove_stop_words'
]

NAME = 'DataFrame Text Normalizer'

DESCRIPTION = f'''\
Use this tool if you want to normalize texts from columns of a DataFrame (or a convertible object).
For each column requested, "col", a new column "col::normalized_text" will be appended. It contains, for each value of "col" \
the normalized text.
This tool does not need translation. In fact, it can process multiple languages.
'''
OUTPUT_TYPE = str(pd.DataFrame)
TOOL_INPUT = f'''
A JSON object that contains these fields:

    - The DataFrame or object convertible to DataFrame. Marked as "{DATAFRAME}".
    - A list of objects for each column whose texts will be normalized. Marked as "{COLUMNS}". For each column, the object must contain:
        - The name of the column as string. Marked as "{COLUMN_NAME}".
        - A list of admitted pos tags from the Universal POS Tag set. Marked as "{ADMITTED_POS_TAGS}"-
        - A boolean that indicates if you want to remove stop words. Marked as "{REM_STOP_WORDS}".

[FORMAT]
```json
{{
    "{DATAFRAME}": pd.DataFrame | object,
    "{COLUMNS}": list[dict]
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DATAFRAME: [
        {"name": "Pablo", "answer1": "It was going nowhere.", "answer2": "He just wanted to go home."}, 
        {"name": "Francisco", "answer1": "We really wanted that gift.", "answer2": "I wish he can deal with it."}
    ],
    COLUMNS: [
        {
            COLUMN_NAME: 'answer1',
            ADMITTED_POS_TAGS: ['ADJ', 'ADV', 'NOUN', 'PROPN', 'VERB'],
            REM_STOP_WORDS: True
        },
        {
            COLUMN_NAME: 'answer2',
            ADMITTED_POS_TAGS: ['NOUN', 'VERB'],
            REM_STOP_WORDS: False
        }
    ]
}, indent=2)}
```
[/EXAMPLE]
'''