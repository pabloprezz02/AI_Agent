from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
import pandas as pd
import json


LIST = 'list'
DICTIONARY = 'dictionary'
DATAFRAME = 'dataframe'


class CellExtractor(KeysBasedInputTool):

    KEYS = [OBJECT, ELEM] = ['object', 'elements']

    EXTRACTED_ELEMENTS = 'extracted_elements'
    FIELDS = 'fields'

    name = 'Dict Or List Elements Extractor'

    description = f'''\
Use this tool if you want to perform one of this operations:
    - Extract fields from a list using its indexes.
    - Extract values from a dictionary using its keys.
The indexes or keys will be included in "{ELEM}".
If will return a dictionary that contains two fields:
    1. "{FIELDS}" that contains "{ELEM}".
    2. "{EXTRACTED_ELEMENTS}" with the extracted elements from the object.
If the length of "{ELEM}" is 1, {EXTRACTED_ELEMENTS} will only contain one value. Otherwise, it will contain a list.
'''
    
    inputFormat = f'''\
A JSON that contains these fields:
    
    - The list or dictionary where to extract elements. Marked as "{OBJECT}".
    - The list of indexes or keys to be extracted. Marked as "{ELEM}".

[FORMAT]
```json
{{
    "{OBJECT}": list | dict,
    "{ELEM}": int | str | list[int] | list[str]
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps({
    OBJECT: {
        'name': 'Francis',
        'surname': 'Schrodinger',
        'date_of_birth': '02/01/1955'
    },
    ELEM: ['name', 'date_of_birth']
}, indent=2, ensure_ascii=True)}
```
[/EXAMPLE]
'''


    @classmethod
    def extractListElements(cls, object: list, indexes: list[int]) -> list | object:
        return [object[index] for index in indexes]
        

    @classmethod
    def extractDictionaryElements(cls, object: dict, keys: list[str]) -> list | object:
        return [object[key] for key in keys]


    @classmethod
    def getElement(cls, object: list | dict, elements: list):
        try:
            extracted = None
            if isinstance(object, dict): extracted = cls.extractDictionaryElements(object, elements)
            elif isinstance(object, list): extracted = cls.extractListElements(object, elements)
            else:
                raise Exception(f'{object} is not a list nor a dictionary.')
            if len(elements) == 1: return extracted[0]
            return extracted
        except Exception as e:
            return f'{cls.name} could not perform the operation. The raised exception was "{e}".'
        
    
    def exec(self, input):
        CE = CellExtractor
        input = CE._parseInput(input)
        object = input[CE.OBJECT]
        elements = input[CE.ELEM]
        if not isinstance(elements, list): elements = [elements]
        return {
            CE.FIELDS: elements,
            CE.EXTRACTED_ELEMENTS: CE.getElement(object, elements)
        }


class DataFrameCellExtractor(KeysBasedInputTool):

    KEYS = [DATAFRAME, ELEMENTS, ILOC] = ['dataframe', 'elements', 'iloc']

    FIELDS = 'fields'
    EXTRACTED_ELEMENTS = 'extracted_elements'

    name = 'DataFrame Elements Extractor'

    description = f'''\
Use this tool if you want to extract specific elements from a DataFrame. If more than one element is requested, the \
response will include only the element. Otherwise, the elements will be inside a list. For a list of elements, "{ELEMENTS}" and \
a DataFrame "df", the tool will return the object:
{{
    "{FIELDS}": [elem for elem in {ELEMENTS}],
    "{EXTRACTED_ELEMENTS}": [df.iloc[row][col] for row, col in {ELEMENTS}] if {ILOC} else [df.loc[row][col] for row, col in {ELEMENTS}]
}}
If len({ELEMENTS}) > 1. Otherwise, it will return:
{{
    "{FIELDS}": [elem for elem in {ELEMENTS}],
    "{EXTRACTED_ELEMENTS}": ([df.iloc[row][col] for row, col in {ELEMENTS}] if {ILOC} else [df.loc[row][col] for row, col in {ELEMENTS}])[0]
}}
'''
    
    inputFormat = f'''\
A JSON object that contains these fields:
    - The DataFrame where to extract fields, marked as "{DATAFRAME}".
    - The elements to extract, marked as "{ELEMENTS}".
    - A boolean that indicates whether the extraction will be performed using "iloc" from Pandas DataFrame's. Marked as "{ILOC}".

[FORMAT]
```json
{{
    "{DATAFRAME}": pd.DataFrame,
    "{ELEMENTS}": list,
    "{ILOC}": boolean
}}
```
[/FORMAT]
'''


    @classmethod
    def extractElements(cls, df: pd.DataFrame, elements, iloc: bool):
        if iloc:
            return [df.iloc[element[0]][element[1]] for element in elements]
        else:
            return [df.loc[element[0]][element[1]] for element in elements]

    
    @classmethod
    def extract(cls, df: pd.DataFrame, elements, iloc: bool):
        try:
            elements = cls.extractElements(df, elements, iloc)
            if len(elements) == 1:
                return elements[0]
            return elements
        except Exception as e:
            return f'{cls.name} could not perform the operation. The raised exception was "{e}"'
        
    
    def exec(self, input):
        DFCE = DataFrameCellExtractor
        input = DFCE._parseInput(input)
        df = DFCE._convertToDataFrame(input[DFCE.DATAFRAME])
        elements = input[DFCE.ELEMENTS]
        elements = elements if isinstance(elements, list) else [elements]
        iloc = bool(input[DFCE.ILOC])
        return {
            DFCE.FIELDS: elements,
            DFCE.EXTRACTED_ELEMENTS: DFCE.extract(df, elements, iloc)
        }



def main():
    dfce = DataFrameCellExtractor()
    df = pd.DataFrame({
        'a': range(100),
        'b': range(100, 200)
    })
    extracted = dfce.exec({
        dfce.DATAFRAME: df,
        dfce.ELEMENTS: [[50, 'a']],
        dfce.ILOC: False
    })
    print(extracted)


if __name__ == '__main__':
    main()