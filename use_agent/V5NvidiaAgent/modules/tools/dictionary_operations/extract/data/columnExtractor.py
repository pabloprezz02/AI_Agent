import json
import pandas as pd

TOOL_DICT = 'dataframe'
TOOL_COLUMNS = 'columns'

TOOL_NAME = 'Column Extractor'
TOOL_DESCRIPTION = '''\
Use this tool if you want to extract certain columns from a DataFrame object (or an object that can be converted to one). It will return another DataFrame object with the extracted columns.
It returns a DataFrame whose columns are the ones specified for extraction. \
'''
TOOL_INPUT_FORMAT = f'''\
A JSON object that contains these fields:

    - The dataframe from which you want to extract columns. Marked as "{TOOL_DICT}".
    - A list of the columns you want to extract. Marked as "{TOOL_COLUMNS}".

[FORMAT]
```json
{{
    "{TOOL_DICT}": pd.DataFrame,
    "{TOOL_COLUMNS}": list[str]
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    TOOL_DICT: {
        'name': ['Pablo', 'Salva', 'Ivan'],
        'age': [23, 22, 24],
        'degree': ['Computer Science', 'Laws', 'Mathematics']
    },

    TOOL_COLUMNS: ['name', 'degree']
}, indent=2)}
```

It would return {json.dumps({'name': ['Pablo', 'Salva', 'Ivan'], 'degree': ['Computer Science', 'Laws', 'Mathematics']}, indent=2)}
[/EXAMPLE]
'''
TOOL_OUTPUT_TYPE = str(pd.DataFrame)