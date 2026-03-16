import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class RowsEliminator(KeysBasedInputTool):

    KEYS = [DATA, ROWS, ILOC] = ['data', 'rows', 'iloc']
    
    name = 'Rows Eliminator'

    description = f'''\
Use this tool if you want to remove rows from a DataFrame (or DataFrame-like object). The output of the tool will be the original DataFrame \
without the rows indicated in the input.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to remove rows. Marked as "{DATA}".
    - A boolean that indicates whether the tool will use df.iloc[...] for removing rows. Marked as "{ILOC}". If true, it will use implicit indexes (iloc), while, if false, it iwill use df.loc[...].
    - A list of the indexes of the rows to be removed. Marked as "{ROWS}".

[FORMAT]
```json
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{ILOC}": {str(bool)},
    "{ROWS}": list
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
        ILOC: True,
        ROWS: [2, 4, 6, 8]
    }, indent=2)
}
[/EXAMPLE]
'''
    
    @classmethod
    def removeImplicitRows(cls, df: pd.DataFrame, rows: list):
        indexes = [i for i in range(df.shape[0]) if i not in rows]
        return df.iloc[indexes]


    @classmethod
    def removeExplicitRows(cls, df: pd.DataFrame, rows: list):
        indexes = [index for index in df.index if index not in rows]
        return df.loc[indexes]

    @classmethod
    def removeRows(cls, df: pd.DataFrame, rows: list, iloc: bool):
        if iloc: return cls.removeImplicitRows(df, rows)           
        return cls.removeExplicitRows(df, rows)
    
    def exec(self, input):
        RE = RowsEliminator
        input = RE._parseInput(input)
        df = RE._convertToDataFrame(input[RE.DATA])
        rows = input[RE.ROWS]
        iloc = input[RE.ILOC]
        return RE.removeRows(df, rows, iloc)