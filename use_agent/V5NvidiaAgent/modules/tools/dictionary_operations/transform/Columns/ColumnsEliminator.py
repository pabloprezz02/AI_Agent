import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class ColumnsEliminator(KeysBasedInputTool):

    KEYS = [DATA, COLUMNS] = ['data', 'columns']
    
    name = 'Columns Eliminator'

    description = f'''\
Use this tool if you want to remove columns from a DataFrame (or DataFrame-like object). The output of the tool will be the original DataFrame \
without the columns indicated in the input.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to remove rows. Marked as "{DATA}".
    - A list of the names of the columns to be removed. Marked as "{COLUMNS}".

[FORMAT]
```json
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{COLUMNS}": list
}}
```
[/FORMAT]

[EXAMPLE]
{
    json.dumps({
        DATA: {
            'a': [i for i in range(10, 100, 10)],
            'b': [i for i in range(20, 200, 20)],
            'c': ['a'] * 9
        },
        COLUMNS: ['b', 'c']
    }, indent=2)
}
[/EXAMPLE]
'''
    
    @classmethod
    def removeColumns(cls, df: pd.DataFrame, columns: list[str]):
        stayColumns = [col for col in df.columns if col not in columns]
        return df[stayColumns]
    
    def exec(self, input):
        CE = ColumnsEliminator
        input = CE._parseInput(input)
        df = CE._convertToDataFrame(input[CE.DATA])
        columns = input[CE.COLUMNS]
        return CE.removeColumns(df, columns)