import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class DF_Sorter(KeysBasedInputTool):
    KEYS = [DATAFRAME, COLUMN, ASCENDING] = ['dataframe', 'column', 'ascending']

    name = 'DataFrame Sorter'
    description = f'''\
Use this tool if you want to sort a DataFrame or any convertible object according to a column. It will return a sorted copy of the DataFrame.
In case of error, it will return the original, not-sorted DataFrame.
'''
    inputFormat = f'''\
A JSON object that contains these fields:
    - The DataFrame to sort (or convertible object). Marked as "{DATAFRAME}".
    - The column to sort. Marked as "{COLUMN}".
    - A boolean that indicates if sorting will be ascending ({True}) or descending ({False}).

[FORMAT]
```json
{{
    "{DATAFRAME}": DataFrame,
    "{COLUMN}": str,
    "{ASCENDING}": bool
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DATAFRAME: {
        'name': ['Zacarias', 'Alvaro', 'Almudena'],
        'age': [34, 22, 23] 
    },
    COLUMN: "name",
    ASCENDING: True
}, indent=2)}
```
[/EXAMPLE]
'''
    outputType = 'DataFrame'

    @classmethod
    def sortDF(cls, df: pd.DataFrame, column: str, ascending: bool):
        try:
            return df.sort_values(column, ascending=ascending)
        except:
            return pd.DataFrame(df)


    def exec(self, input):
        parsedInput = DF_Sorter._parseInput(input)
        df = DF_Sorter._convertToDataFrame(parsedInput[DF_Sorter.DATAFRAME])
        column = parsedInput[DF_Sorter.COLUMN]
        ascending = parsedInput[DF_Sorter.ASCENDING]
        return DF_Sorter.sortDF(df, column, ascending)