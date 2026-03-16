import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from enum import Enum

class ModificationType(Enum):
    REMOVE_COLUMNS = ('remove_columns', 'removing columns from a dictionary')
    REMOVE_ROWS = ('remove_rows', 'removing rows from a dictionary')
    ADD_COLUMNS = ('add_columns', 'add columns to a dictionary')
    ADD_ROWS = ('add_rows', 'add rows to a dictionary')
    CREATE_DICTIONARY = ('create_object', 'create a new DataFrame.')
    CHANGE_COLUMNS_NAMES = ('rename_columns', 'rename columns from the DataFrame.')

def listModTypes():
    modificationTypes = ''
    for modType in ModificationType:
        modificationTypes += f'\n\t · "{modType.value[0]}": {modType.value[1]}'
    return modificationTypes


class DataFrameCreator(KeysBasedInputTool):
    KEYS = [DICTIONARY] = ['dictionary']

    name = 'DataFrame Creator'

    description = f'''\
Use this tool if you want to create a DataFrame. It will return a new DataFrame. \
'''
    
    inputFormat = f'''\
A JSON object that has this field:
    
    - A DataFrame-like object (in other words, an object x such that pd.DataFrame(x) returns a DataFrame). Marked as "{DICTIONARY}".

[FORMAT]
```json
{{
    "{DICTIONARY}": DataFrame-like
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    DICTIONARY: {
        'name': ['Pablo', 'Juan'],
        'answer': ['Two equals two', 'Today is Wednesday']
    }
}, indent=2)}
```
[/EXAMPLE]
'''

    def exec(self, input):
        DC = DataFrameCreator
        input = DC._parseInput(input)
        try:
            return pd.DataFrame(input[DC.DICTIONARY])
        except Exception as e:
            return f'An error has occurred: "{e}"'


class DictionaryModifier(KeysBasedInputTool):

    KEYS = [DATA, MOD_TYPE, COLUMNS, VALUES, ROWS_INDEXES] = ['dataframe', 'modification_type', 'columns', 'values', 'rows_indexes']
    ADDITIONAL_ARGS = {
        ModificationType.ADD_COLUMNS: [COLUMNS, VALUES],
        ModificationType.REMOVE_COLUMNS: [COLUMNS],
        ModificationType.ADD_ROWS: [VALUES],
        ModificationType.REMOVE_ROWS: [ROWS_INDEXES],
        ModificationType.CHANGE_COLUMNS_NAMES: [COLUMNS, VALUES]
    }

    name = 'DataFrame modifier'
    description = f'''\
Use this tool if you want to remove columns, remove rows, add columns, add rows or change columns name to a DataFrame (or an object that can be converted to DataFrame).
It will return the DataFrame with the applied modification.
'''

    inputFormat = f'''\
A JSON object that contains these fields:

    - The DataFrame you want to modify. Marked as "{DATA}". If you want to create a new one, {json.dumps(None)}.
    - The modification type, marked as "{MOD_TYPE}". Its value is: {listModTypes()}
    - The necessary arguments for the modification:
        · If you want to remove columns, a list of them. Marked as "{COLUMNS}".
        · If you want to add columns, a list of the names ("{COLUMNS}") and the values ("{VALUES}").
        · If you want to remove rows, a list of indexes to remove. Marked as "{ROWS_INDEXES}".
        · If you want to add rows, a list of values. Marked as "{VALUES}".
        · If you want to change Dataframe columns' names, a list of the columns ("{COLUMNS}") and the the new names ("{VALUES}"). It is possible to specify only some columns.

FORMAT
```json
{{
    "{DATA}": pd.DataFrame,
    "{MOD_TYPE}": str
    "{COLUMNS}": list[str] | None,
    "{VALUES}": list | None,
    "{ROWS_INDEXES}": list[int] | None
}}
```

EXAMPLE 1
```json
{json.dumps({
    DATA: {"user": ["Pablo", "Pérez"], "age": [23, 22]},
    MOD_TYPE: ModificationType.REMOVE_COLUMNS.value[0],
    COLUMNS: ["age"],
    VALUES: None,
    ROWS_INDEXES: None
}, indent=2)}
```

EXAMPLE 2
```json
{json.dumps({
    DATA: {"user": ["Pablo", "Pérez"], "age": [23, 22]},
    MOD_TYPE: ModificationType.ADD_COLUMNS.value[0],
    COLUMNS: ["city", "country"],
    VALUES: [["Murcia", "Paris"], ["Spain", "France"]],
    ROWS_INDEXES: None
}, indent=2)}
```

EXAMPLE 3
```json
{json.dumps({
    DATA: {"user": ["Pablo", "Pérez"], "age": [23, 22]},
    MOD_TYPE: ModificationType.ADD_ROWS.value[0],
    COLUMNS: None,
    VALUES: [["Max", 21], ["Charles", 24]],
    ROWS_INDEXES: None
}, indent=2)}
```

EXAMPLE 4
```json
{json.dumps({
    DATA: {"user": ["Pablo", "Pérez"], "age": [23, 22]},
    MOD_TYPE: ModificationType.REMOVE_ROWS.value[0],
    COLUMNS: None,
    VALUES: None,
    ROWS_INDEXES: [1]
}, indent=2)}
```

EXAMPLE 5
```json
{json.dumps({
    DATA: {"user": ["Pablo", "Pérez"], "age": [23, 22]},
    MOD_TYPE: ModificationType.CHANGE_COLUMNS_NAMES.value[0],
    COLUMNS: ["user", "age"],
    VALUES: ["Usuario", "Edad"],
    ROWS_INDEXES: None
}, indent=2)}
```
'''
    outputType = str(pd.DataFrame)
    
    def exec(self, input) -> pd.DataFrame:
        parsedInput = DictionaryModifier._parseInput(input)
        return makeModifications(parsedInput)


def getModType(modification: str):
    for modType in ModificationType:
        if modType.value[0] == modification:
            return modType
    raise Exception(f'{modification} is not a valid modification type.')

def makeModifications(input) -> pd.DataFrame:
    
    modType = getModType(input[DictionaryModifier.MOD_TYPE])
    if input[DictionaryModifier.DATA] is not None:
        df = DictionaryModifier._convertToDataFrame(input[DictionaryModifier.DATA])
    else:
        df = pd.DataFrame()
    columns = input[DictionaryModifier.COLUMNS]
    values = input[DictionaryModifier.VALUES]
    indexes = input[DictionaryModifier.ROWS_INDEXES]

    if modType == ModificationType.REMOVE_COLUMNS:    
        df = removeColumns(df, columns)
    elif modType == ModificationType.ADD_COLUMNS:
        df = addColumns(df, columns, values)
    elif modType == ModificationType.REMOVE_ROWS:
        df = removeRows(df, indexes)
    elif modType == ModificationType.ADD_ROWS:
        df = addRows(df, values)
    elif modType == ModificationType.CREATE_DICTIONARY:
        df = pd.DataFrame(values)
    elif modType == ModificationType.CHANGE_COLUMNS_NAMES:
        df = changeCols(df, columns, values)

    return df


def removeColumns(df: pd.DataFrame, columns: list[str]):
    columnsToLeave = [col for col in list(df.columns) if col not in columns]
    newDf = df[columnsToLeave]
    return newDf


def addColumns(df: pd.DataFrame, columns: list[str], values):
    columns = list(columns)
    values = list(values)
    newDf = pd.DataFrame(df)
    for i in range(len(columns)):
        newDf[columns[i]] = list(values[i])
    return newDf


def removeRows(df: pd.DataFrame, indexes: list[int]):
    newDF = pd.DataFrame(df)
    return newDF.iloc[[i for i in range(newDF.shape[0]) if i not in indexes]]


def addRows(df: pd.DataFrame, values):
    cols = df.columns
    valuesAsDf = pd.DataFrame(values, columns=cols)
    return pd.concat([df, valuesAsDf], ignore_index=True)


def changeCols(df: pd.DataFrame, columns, values):
    newDF = pd.DataFrame(df)
    columnsDict = {col: val for col, val in zip(columns, values)}
    newDF = newDF.rename(columns=columnsDict)
    return newDF