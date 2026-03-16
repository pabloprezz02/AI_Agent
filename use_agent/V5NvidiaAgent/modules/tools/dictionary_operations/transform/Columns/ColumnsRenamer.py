import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class ColumnsRenamer(KeysBasedInputTool):

    KEYS = [DATA, COLUMNS_AND_NEW_NAME] = ['data', 'columns_and_new_name']
    
    name = 'Columns Renamer'

    description = f'''\
Use this tool if you want to rename columns of a DataFrame, or DataFrame-like object. It will return a copy of the original DataFrames with \
the columns renamed as requested.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to rename columns. Marked as "{DATA}".
    - A dictionary that maps each previous column (key) to its new name (value). Marked as "{COLUMNS_AND_NEW_NAME}".

[FORMAT]
```json
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{COLUMNS_AND_NEW_NAME}": dict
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
        COLUMNS_AND_NEW_NAME: {
            'a': 'Ten_to_Hundred',
            'b': 'Twenty_to_Two_Hundred'
        }
    }, indent=2)
}
[/EXAMPLE]
'''
    
    @classmethod
    def renameColumns(cls, df: pd.DataFrame, columns: dict[str, str]):
        newDF = pd.DataFrame(df)
        newDF = newDF.rename(columns=columns)
        return newDF
    

    def exec(self, input):
        CR = ColumnsRenamer
        input = CR._parseInput(input)
        df = CR._convertToDataFrame(input[CR.DATA])
        columns = input[CR.COLUMNS_AND_NEW_NAME]
        return CR.renameColumns(df, columns)