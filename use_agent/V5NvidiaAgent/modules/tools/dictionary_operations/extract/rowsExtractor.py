import json
import pandas as pd

from modules.tools.tool import KeysBasedInputTool

class RowsExtractor(KeysBasedInputTool):

    KEYS = [
        DATAFRAME,
        INDEXES,
        IGNORE_DATAFRAME_INDEXES
    ] = ['dataframe', 'indexes', 'ignore_dataframe_indexes']

    ERROR_FIELD = 'error'

    name = 'DataFrame_rows_extractor'

    description = f'''\
Use this tool if you want to extract certain rows from a DataFrame or any object convertible to DataFrame.
It will return a DataFrame that includes only the asked rows. In case of error, it will return this object:
```json
{{
    "{ERROR_FIELD}": a string with the error,
    "{DATAFRAME}": the original DataFrame
}}
```
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:

    - The object whose rows you want to extract. Marked as "{DATAFRAME}".
    - A list of the indexes you want to extract. Marked as "{INDEXES}".
    - A boolean that indicates if you want to ignore the indexes of the DataFrame. If {True}, rows will be extracted using df.iloc[indexes]. If {False}, rows will be extracted using df.loc[indexes]. Marked as "{IGNORE_DATAFRAME_INDEXES}".

FORMAT
```json
{{
    "{DATAFRAME}": DataFrame,
    "{INDEXES}": {str(list[int])},
    "{IGNORE_DATAFRAME_INDEXES}": {str(bool)}
}}
```

EXAMPLE
```json
{json.dumps({
    DATAFRAME: {
        'zero_to_ten': list(range(11)),
        'ten_to_twenty': list(range(10, 21))
    },
    INDEXES: list(range(10, 20)),
    IGNORE_DATAFRAME_INDEXES: True
}, indent=2)}
```
'''
    
    @classmethod
    def getRows(cls, df: pd.DataFrame, indexes: list[int], ignore_indexes: bool):
        if ignore_indexes:
            return df.iloc[indexes]
        else:
            return df.loc[indexes]
        
    
    def exec(self, input):
        RE = RowsExtractor
        parsedInput = RE._parseInput(input)
        df = RE._convertToDataFrame(parsedInput[RE.DATAFRAME])
        indexes = parsedInput[RE.INDEXES]
        ignoreIndexes = parsedInput[RE.IGNORE_DATAFRAME_INDEXES]

        try:
            return RE.getRows(df, indexes, ignoreIndexes)
        except Exception as e:
            return {
                RE.ERROR_FIELD: str(e),
                RE.DATAFRAME: df
            }