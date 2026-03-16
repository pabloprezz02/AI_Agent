import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class RowsExtractor(KeysBasedInputTool):

    KEYS = [DATA, ROWS, ILOC] = ['data', 'rows', 'iloc']
    
    name = 'Rows Extractor'

    description = f'''\
Use this tool if you want to extract rows from a DataFrame (or DataFrame-like object). The output of the tool will be a new DataFrame that \
contains, exclusively, the rows indicated in the input.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame, or DataFrame-like object, where to extract rows. Marked as "{DATA}".
    - A boolean that indicates whether the tool will use df.iloc[...] for extracting rows. Marked as "{ILOC}". If true, it will use implicit indexes (iloc), while, if false, it iwill use df.loc[...].
    - A list of the indexes of the rows to be extracted. Marked as "{ROWS}".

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
    def extractRows(cls, df: pd.DataFrame, rows: list, iloc: bool):
        if iloc:
            return df.iloc[rows]
        return df.loc[rows]
    
    def exec(self, input):
        input = RowsExtractor._parseInput(input)
        df = RowsExtractor._convertToDataFrame(input[RowsExtractor.DATA])
        rows = input[RowsExtractor.ROWS]
        iloc = input[RowsExtractor.ILOC]
        return RowsExtractor.extractRows(df, rows, iloc)