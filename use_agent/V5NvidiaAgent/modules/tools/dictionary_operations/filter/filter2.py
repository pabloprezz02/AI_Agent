import pandas as pd
import json

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.queryLLM.llm import LLM_Client
from V5NvidiaAgent.modules.serialization.default_serializer import default_serialize

from V5NvidiaAgent.modules.tools.dictionary_operations.filter.data_schema.index import *


class Filter(KeysBasedInputTool):
    
    KEYS = [DATA, QUERY] = ['data', 'query']

    name = 'DataFrame Filter'

    description = f'''\
Use this tool in order to filter a DataFrame or DataFrame-like object (in other words, an object that can be converted to DataFrame). \
It will return a copy of the DataFrame/DataFrame-like object with a filter operation based on a natural language query.
The filter operation should be simple, and consist only in extracting data that fulfils a logical condition.
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    
    - The DataFrame or DataFrame-like object to filter. Marked as "{DATA}".
    - The filter query, in natural language. Marked as "{QUERY}". This query should be as clear and informative as possible.

[FORMAT]
{{
    "{DATA}": DataFrame | DataFrame-like,
    "{QUERY}": {str(str)}
}}
[/FORMAT]

[EXAMPLE]
{
    json.dumps(
        {
            DATA: {
                'a': list(range(10)),
                'b': list(range(10, 20)),
                'c': [[i for i in range(j + 1)] for j in range(10)]
            },
            QUERY: 'Filter the DataFrame to retrieve the rows where column "a" is less than or equal to 9, column "b" is greater than or equal to 15, and the length of the list in column "c" is greater than 4.'
        }
    , indent=2)
}
[/EXAMPLE]
'''
    
    def exec(self, input):
        input = Filter._parseInput(input)
        df = Filter._convertToDataFrame(input[Filter.DATA])
        query = input[Filter.QUERY]
        return _tryDFFilter(df, query)


IS_POSSIBLE = 'is_possible'
LOGICAL_CONDITION = 'logical_condition'
MAX_SAMPLES: int = 10


def _getColumnInformation(column: list, name: str):
    strotCategory = getDataType(column)
    colName = name
    dataType = pd.DataFrame({'col': column}).dtypes['col'].name
    stats = getStatistics(column, strotCategory)
    if dataType == 'object':
        stats.pop('(Minimum String Length, Max String Length)', None)
    samples = column[:MAX_SAMPLES]
    return {
        'Column Name': colName,
        'Data Type': dataType,
        'Statistics': stats,
        'Samples': samples
    }


def _createDFSchema(df: pd.DataFrame):
    dfCopy = pd.DataFrame(df)
    schema = []
    for column in dfCopy.columns:
        name = column
        columnInfo = _getColumnInformation(df[column].to_list(), name)
        schema += [columnInfo]
    return schema

    
def _getQueryPrompt(dfLike: object, filterQuery: str, dfSchema: list):
    df = pd.DataFrame(dfLike)

    return f'''\
You are an expert in the library Pandas from Python. You are tasked with filtering a DataFrame according to the following query:

[Query]
{filterQuery}
[/Query]

You are given the schema of the DataFrame, which includes some metrics about its columns that may be useful for you. The schema is:

[Schema]
{json.dumps(dfSchema, indent=1, default=default_serialize)}
[/Schema]

And the truncated output of the DataFrame is:

[Truncated_DF]
{str(df)}
[Truncated_DF]

You have to respond, only, with an object that contains these fields:
    - A boolean that indicates whether the filter operation can be performed using DataFrame's logical conditions (e.g. df[*condition*]). Marked as "{IS_POSSIBLE}".
    - The logical condition, as a string. Marked as "{LOGICAL_CONDITION}". If "{IS_POSSIBLE}" is False, this field has to be {None}.

Logical conditions may include vectorized pandas operations such as comparisons, boolean operators, and Series methods like .str.len(). \
It will be evaluated using function "eval()" in Python. As a result, never write unsecure code here. If the query requires unsecure code, "{IS_POSSIBLE}" has to be false.

[EXAMPLE]
The input DataFrame is 

{pd.DataFrame(
    {
        'a': list(range(10)),
        'b': list(range(10, 20)),
        'c': [[i for i in range(j + 1)] for j in range(10)]
    })}

And the filter query is 

[QUERY]
'Filter the DataFrame to retrieve the rows where column "a" is less than or equal to 9, column "b" is greater than or equal to 15, and the length of the list in column "c" is greater than 4.'
[/Query]

Your response would have to be:
```json
{
    json.dumps({
        IS_POSSIBLE: True,
        LOGICAL_CONDITION: "(df['a'] <= 9) & (df['b'] <= 15) & (df['c'].str.len() > 4)" 
    })
}
```
[/EXAMPLE]
'''


def _getManualPrompt(df: pd.DataFrame, query: str):

    return f'''\
I need you to fulfill a requested filter operation in a dictionary, according to a natural language query. You only have to return the filtered dictionary. The query is:

[Query]
{query}
[/Query]

And the dictionary is:

[Dictionary]
{json.dumps(df.to_dict(), indent=2)}
[/Dictionary]
'''


def _manualFilter(df: pd.DataFrame, query: str):
    prompt = _getManualPrompt(df, query)
    newDF = pd.DataFrame(
        LLM_Client.getInstance().queryJSON(prompt)
    )
    return newDF


def _tryDFFilter(dfLike: object, query: str):
    df = pd.DataFrame(dfLike)
    schema = _createDFSchema(df)
    prompt = _getQueryPrompt(df, query, schema)
    response = LLM_Client.getInstance().queryJSON(prompt)
    isPossible, condition = response[IS_POSSIBLE], response[LOGICAL_CONDITION]
    if not isPossible: return _manualFilter(df, query)
    try:
        return df[pd.eval(condition, engine='python')]
    except:
        return _manualFilter(df, query)


def main():
    df = pd.DataFrame({
                'a': list(range(10)),
                'b': list(range(10, 20)),
                'c': [[i for i in range(j + 1)] for j in range(10)]
            })
    print(_tryDFFilter(df, 'I want rows where "c" contains the value 8.'))


if __name__ == '__main__':
    main()