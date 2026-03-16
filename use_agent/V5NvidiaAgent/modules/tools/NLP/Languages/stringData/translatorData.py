import json
import pandas as pd

[TOOL_DICTLIKE, TOOL_COLS] = ['dataframe', 'columns']

TOOL_NAME = "DataFrame Column Translator"

TOOL_DESCRIPTION = f'''\
Use this tool if you want to translate certain columns of a DataFrame or an object convertible to DataFrame.
For every requested translation with column "c" and language "lang", it will append a new column, named "c::translation::lang" that contains its translations.
'''
TOOL_INPUT_FORMAT = f'''\
A JSON object that contains these fields:

    - The DataFrame object. Marked as "{TOOL_DICTLIKE}".
    - A dictionary whose keys are columns and values are either ISO 639 codes or a list of ISO 639 codes. A key is a column \
to be translated and its values are destination languages.

[FORMAT]
{{
    "{TOOL_DICTLIKE}": pd.DataFrame,
    "{TOOL_COLS}": dict[str, str | list[str]]
}}
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    TOOL_DICTLIKE: {
        "user": ['@pabloprezz', '@MaxVerstappen'],
        "answer": ['Me encantaría saber cantar.', 'Mate, is this guy blind?']
    },
    TOOL_COLS: {
        "answer": ['fr', 'en']
    }
}, indent=2)}
```
[/EXAMPLE]
'''

TOOL_OUTPUT_TYPE = str(pd.DataFrame)