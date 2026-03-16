import json
import pandas as pd

DICT = 'dataframe'
COLUMNS = 'columns'
APPEND_FULL_LANG_NAME = 'append_language_name'

DESCRIPTION = f'''\
\
Use this tool to detect language of a DataFrame columns (or an object convertible to DataFrame).
For every column requested, "c", it will append:
    - A new column, "c::languages", that contains the ISO 639 code of every element in the column.
    - A new column, "c::languages::confidence", with the detection confidence between 0 and 1. The higher confidence is, the better is the detection. 
    - If "{APPEND_FULL_LANG_NAME}" is true, a new column "c::languages::full_name" with the complete language name. E.g, for an ISO Code 'en', its value would be 'english'.
\
'''


_EXAMPLE_COLUMNS = ['answer1', 'answer2']

_EXAMPLE_DICT = {
    'name': ['Pablo', 'Paula', 'Andrés'],
    _EXAMPLE_COLUMNS[0]: [
        'Me encantaría ir a Barcelona.',
        'Siempre he querido un perro.',
        'No me gusta lavar los platos.'
    ],
    _EXAMPLE_COLUMNS[1]: [
        'Je voudrais voyager à Paris.',
        'Si tu fais ce que je dis, tu veras les résultats.',
        'Si tu ne fermes pas ta bouche, je m\'en vais.'
    ]
}


INPUT_FORMAT = f'''\
\
A JSON object that contains these fields:

    - The DataFrame that contains the columns. Marked as "{DICT}."
    - A list of the columns whose language you want to detect. Marked as "{COLUMNS}".
    - A boolean that indicates if you want to add also columns with the full name of languages (apart from its ISO 639 code). Marked as "{APPEND_FULL_LANG_NAME}".

[FORMAT]
```json
{{
    "{DICT}": pd.DataFrame,
    "{COLUMNS}": list[str],
    "{APPEND_FULL_LANG_NAME}": bool
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DICT: _EXAMPLE_DICT,
    COLUMNS: _EXAMPLE_COLUMNS,
    APPEND_FULL_LANG_NAME: True
}, indent=2)}
```
[/EXAMPLE]
'''

OUTPUT_TYPE = str(pd.DataFrame)