import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.dictionary_operations.extract.data import columnExtractor as ce

class ColumnExtractor(KeysBasedInputTool):

    KEYS = [DICT_LIKE, COLUMNS] = [ce.TOOL_DICT, ce.TOOL_COLUMNS]

    name = ce.TOOL_NAME
    description = ce.TOOL_DESCRIPTION
    inputFormat = ce.TOOL_INPUT_FORMAT
    outputType = ce.TOOL_OUTPUT_TYPE

    @classmethod
    def extractColumns(cls, dictLike, columns: list[str]):
        return _extractColumns(pd.DataFrame(dictLike), columns)

    def exec(self, input):
        parsedInput = ColumnExtractor._parseInput(input)
        dictlike = ColumnExtractor._convertToDataFrame(parsedInput[ColumnExtractor.DICT_LIKE])
        columns = parsedInput[ColumnExtractor.COLUMNS]
        try:
            return ColumnExtractor.extractColumns(dictlike, columns)
        except Exception as e:
            return f'{e}'
        
        

def _extractColumns(df: pd.DataFrame, columns: list[str]):
    return df[columns]