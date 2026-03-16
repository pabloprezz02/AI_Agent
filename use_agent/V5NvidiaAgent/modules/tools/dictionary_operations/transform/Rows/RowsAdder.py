import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class RowsAdder(KeysBasedInputTool):

    KEYS = [DATA, ROWS, IGNORE_INDEX] = ['data', 'rows', 'ignore_index']
    
    name = 'Rows Adder'

    description = f'''\
Use this tool if you want to add new rows to a DataFrame (or DataFrame-like object). It will return a copy of the DataFrame with the \
new rows requested.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to remove rows. Marked as "{DATA}".
    - A dictionary that contains, for each column of the DataFrame, a list of the new values (a DataFrame as orient "list" to be appended). Marked as "{ROWS}".
    - A boolean that indicates if argument "ignore_index" of pd.concat will be included. If true, "ignore_index" will be true. Marked as "{IGNORE_INDEX}".

[FORMAT]
```json
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{ROWS}": dict,
    "{IGNORE_INDEX}": {str(bool)}
}}
```
[/FORMAT]

[EXAMPLE]
{
    json.dumps({
        DATA: {
            'a': [i for i in range(10, 100, 10)],
            'b': [i for i in range(20, 200, 20)]
        },
        ROWS: {
            'a': [101, 102, 103, 104],
            'b': [201, 202, 203, 204]
        },
        IGNORE_INDEX: True
    }, indent=2)
}
[/EXAMPLE]
'''
    
    @classmethod
    def addRows(cls, df: pd.DataFrame, rows: dict, ignoreIndex: bool):
        try:
            return pd.concat([df, pd.DataFrame(rows)], ignore_index=ignoreIndex)
        except Exception as e:
            return f'There was an error while adding columns: "{e}".'
    

    def exec(self, input):
        RA = RowsAdder
        input = RA._parseInput(input)
        df = RA._convertToDataFrame(input[RA.DATA])
        rows = input[RA.ROWS]
        ignoreIndex = input[RA.IGNORE_INDEX]
        return RA.addRows(df, rows, ignoreIndex)