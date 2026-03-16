import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class ColumnsAdder(KeysBasedInputTool):

    KEYS = [DATA, COLUMNS] = ['data', 'columns']
    
    name = 'Columns Adder'

    description = f'''\
Use this tool if you want to add new columns to a DataFrame (or DataFrame-like object). It will return a copy of the DataFrame with the \
new columns requested. If a column previously existed, it will replace its content. Every new column has to be the same length as the already existent.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to remove rows. Marked as "{DATA}".
    - A dictionary that contains the new columns (keys) and its content (values). Marked as "{COLUMNS}".

[FORMAT]
```json
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{COLUMNS}": dict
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
        COLUMNS: {
            'c': ['c'] * 9,
            'd': ['d'] * 9
        }
    }, indent=2)
}
[/EXAMPLE]
'''
    
    @classmethod
    def addColumns(cls, df: pd.DataFrame, columns: dict):
        try:
            for key in columns.keys():
                df[key] = columns[key]
            return df
        except Exception as e:
            return f'There was an error while adding columns: "{e}".'
    

    def exec(self, input):
        CA = ColumnsAdder
        input = CA._parseInput(input)
        df = CA._convertToDataFrame(input[CA.DATA])
        columns = input[CA.COLUMNS]
        return CA.addColumns(df, columns)