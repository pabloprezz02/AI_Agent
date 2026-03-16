import pandas as pd
import numpy as np
import json

from modules.tools.tool import KeysBasedInputTool, Tool, FauxTool
from modules.tools.AgentTool.AgentTool import AgentTool
from modules.tools.text_generation.TextGenator import TextGenerator
import modules.tools.NLP.WordEmbedding.data.calculations as calcs


class _Embedder(KeysBasedInputTool):
    KEYS = [DATAFRAME, COLUMNS] = ['dataframe', 'columns']
    _SUFFIX = '::embedding'

    name = 'DataFrame Embedder'
    description = f'''\
Use this tool if you want to embed textual columns from a DataFrame or any object convertible to DataFrame.
For each column asked, "col", it will append a new column, "col{_SUFFIX}", with the embedded texts.
'''
    inputFormat = f'''
A JSON object that contains these fields:
    - The DataFrame or convertible object. Marked as "{DATAFRAME}".
    - A list of the columns whose texts you want to embed. Marked as "{COLUMNS}".

FORMAT
```json
{{
    "{DATAFRAME}": DataFrame | object,
    "{COLUMNS}": list[str]
}}
```

EXAMPLE
```json
{
    json.dumps({
        DATAFRAME: {
            'name': ['Pablo', 'Maria', 'Maria Jose', 'Manuel'],
            'answers': ['Me gusta el frío', 'I like cold weather', 'J\'aime le froid', 'Me gusta la temperatura helada']
        },
        COLUMNS: ['answers']
    }, indent=2)
}
```
'''
    outputType = 'DataFrame'

    @classmethod
    def getEmbeddingKey(cls, column: str):
        return f'{column}{cls._SUFFIX}'


    @classmethod
    def isAlreadyEmbedded(cls, df: pd.DataFrame, column: str) -> bool:
        key: str = cls.getEmbeddingKey(column)
        if not key in df.columns:
            return False
        for elem in df[key]:
            try:
                np.array(elem, dtype=float)
            except:
                return False
        return True


    @classmethod
    def embedText(cls, text: str):
        embedding = calcs.embedUnique(text)
        return [float(elem) for elem in embedding]


    @classmethod
    def embedTexts(cls, texts: list[str]) -> list[float]:
        embeddings = calcs.embed(texts)
        return [[float(elem) for elem in embedding] for embedding in embeddings]


    @classmethod
    def embedColumn(cls, df: pd.DataFrame, column: str) -> list[np.array]:
        if cls.isAlreadyEmbedded(df, column):
            return df[cls.getEmbeddingKey(column)].to_list()
        
        texts = df[column].to_list()
        return cls.embedTexts(texts)        
        

    @classmethod
    def embed(cls, df: pd.DataFrame, columns: list[str]):
        dfCopy = pd.DataFrame(df)
        for column in columns:
            embeddings = cls.embedColumn(df, column)
            embeddings = [list(elem) for elem in embeddings]
            dfCopy[cls.getEmbeddingKey(column)] = embeddings
        return dfCopy


    def exec(self, input):
        parsedInput = _Embedder._parseInput(input)
        df = _Embedder._convertToDataFrame(parsedInput[_Embedder.DATAFRAME])
        columns = parsedInput[_Embedder.COLUMNS]
        return _Embedder.embed(df, columns)


class _SimilarityCalculator(KeysBasedInputTool):    
    KEYS = [DATAFRAME, COLUMNS] = ['dataframe', 'columns_and_texts']
    _COLUMNS_KEYS = [COL_NAME, REF_TEXT] = ['column_name', 'reference_text']
    _SUFFIX = 'similarity'

    name = 'Similarity Calculator'
    description = f'''\
Use this tool if you want to find the similarity between a text and textual data from columns of a DataFrame.
It will return a list that contains, for each column "col" with reference text "text":
```json
{{
    "{COL_NAME}": "col",
    "{REF_TEXT}": "text",
    "{_SUFFIX}": <<array with similarities between every element of "col" and "text">>
}}
```
'''
    inputFormat = f'''\
A JSON object that contains these fields:

    - The DataFrame object (or any object convertible to DataFrame). Marked as "{DATAFRAME}".
    - A list of objects marked as "{COLUMNS}". Every element is an object with these fields:
        · A string with the column name, marked as "{COL_NAME}".
        · The text to compare. Marked as "{REF_TEXT}".
    
FORMAT
```json
{{
    "{DATAFRAME}": DataFrame | any,
    "{COLUMNS}": [
        ...,
        {{
            "{COL_NAME}": str,
            "{REF_TEXT}": str
        }},
        ...
    ]
}}
```

EXAMPLE
```json
{json.dumps({
    DATAFRAME: {
        'name': ['Pablo', 'María'],
        'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
        'answer2': ['Qué ganas de terminar el trabajo de fin de grado.', 'No quiero llegar a 4º de carrera.']
    },
    COLUMNS: [
        {
            COL_NAME: 'answer1',
            REF_TEXT: 'Quiero que el Aston Martin gane el año que viene'
        },
        {
            COL_NAME: 'answer2',
            REF_TEXT: 'Quiero terminar la carrera.'
        },
    ]
}, indent=2)}
```
'''
    outputType = str(dict[str, str | list[float]])

    @classmethod
    def getTextsSimilarity(cls, refText: str, texts: list[str]) -> list[float]:
        return calcs.getSimilarity(refText, texts)
    

    @classmethod
    def getSimilarityFromEmbedding(cls, refEmbedding: np.ndarray, otherEmbeddings: list[np.ndarray]) -> list[float]:
        return calcs.getSimilarityFromEmbedding(refEmbedding, otherEmbeddings)


    @classmethod
    def getColumnSimilarity(cls, df: pd.DataFrame, column: str, refText: str) -> list[float]:
        return cls.getTextsSimilarity(refText, df[column].to_list())
    

    @classmethod
    def getSimilarities(cls, df: pd.DataFrame, columns: list[dict[str, str]]):
        colNText = [(col[cls.COL_NAME], col[cls.REF_TEXT]) for col in columns]
        df = _Embedder.embed(df, [col for col, _ in colNText])
        similarities = []
        for col, refText in colNText:
            embeddingKey = _Embedder.getEmbeddingKey(col)
            embeddedText = _Embedder.embedText(refText)
            similarities.append({
                cls.COL_NAME: col,
                cls.REF_TEXT: refText,
                'similarities': pd.DataFrame({
                    'text1': df[col].to_list(),
                    'text2': [refText] * df[col].shape[0],
                    cls._SUFFIX: cls.getSimilarityFromEmbedding(embeddedText, df[embeddingKey].to_list())
                })
            })
        return similarities if len(similarities) != 1 else similarities[0]


    @classmethod
    def _isValidColumn(cls, column: any) -> bool:
        if isinstance(column, str):
            try: column = json.loads(column)
            except: return False
        if not isinstance(column, dict): return False
        return (
            set(cls._COLUMNS_KEYS) == set(column.keys())
            and
            (
                isinstance(column[cls.COL_NAME], str)
                and
                isinstance(column[cls.REF_TEXT], str)
            )
        )


    @classmethod
    def _areValidColumns(cls, columns: any) -> bool:
        if isinstance(columns, str):
            try:
                columns = json.loads(columns)
            except:
                return False
        if not isinstance(columns, list):
            return False
        
        for col in columns:
            if not cls._isValidColumn(col): return False
        return True


    def exec(self, input):
        SC = _SimilarityCalculator
        parsedInput = SC._parseInput(input)
        df = SC._convertToDataFrame(parsedInput[SC.DATAFRAME])
        columns = parsedInput[SC.COLUMNS]
        if not SC._areValidColumns(columns):
            raise TypeError(f'{columns} are not valid columns.')
        return SC.getSimilarities(df, columns)


class WordEmbedder(AgentTool):

    KEYS = [DATA, QUERY] = [AgentTool.DATA, AgentTool.PROMPT]

    tools: dict[str, Tool] = {
        _Embedder.name: _Embedder(),
        _SimilarityCalculator.name: _SimilarityCalculator(),
        TextGenerator.name: TextGenerator()
    }

    name = 'Word_Embedder'
    description = f'''\
Use this tool if you want to perform any of these:
    - Get word embeddings from some columns of a DataFrame or any convertible object (you have to specify which columns). It will return a DataFrame with appended embedding columns.
    - Get similarity between a given sentence and texts from columns of a DataFrame or any convertible object (you have to specify columns and texts). 
This tool cannot perform anything else. Do not ask it to perform both operations at the same time. Instead, use it twice.
'''
    inputFormat = f'''\
A JSON object that contains these fields:
    - The DataFrame or convertible object where to perform operations. Marked as "{DATA}".
    - A Natural Language query with the instructions. It has to be complete and include details, and it cannot include operations that cannot be performed by this tool. Marked as "{QUERY}".

FORMAT
```json
{{
    "{DATA}": DataFrame | any,
    "{QUERY}": str 
}}
```

[EXAMPLE 1]
```json
{json.dumps({
    DATA: {
        'name': ['Pablo', 'María'],
        'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
        'answer2': ['Qué ganas de terminar el trabajo de fin de grado.', 'No quiero llegar a 4º de carrera.']
    },
    QUERY: 'I need you to embed columns "answer1" and "answer2" and return the resulting object.' 
}, indent=2)}
```
[/EXAMPLE 1]

[EXAMPLE 2]
```json
{json.dumps({
    DATA: {
        'name': ['Pablo', 'María'],
        'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
        'answer2': ['Qué ganas de terminar el trabajo de fin de grado.', 'No quiero llegar a 4º de carrera.']
    },
    QUERY: 'I need you to calculate the similarities from column "answer1" and the sentence "Me gustaría que el Aston Martin corra en 2026", and from column "answer2" and text "Qué horror llegar al último año de la carrera". Return the resulting object.' 
}, indent=2)}
```
[/EXAMPLE 2]
'''   
    outputType = ' | '.join([tool.outputType for tool in tools.values() if not isinstance(tool, TextGenerator)])


    def __init__(self):
        super().__init__(WordEmbedder.tools, EmbedderFauxTool())


class EmbedderFauxTool(FauxTool):

    KEYS = [DATA] = ['data']

    description = f'''Use this tool if you've already performed the asked operation or the answer to User\'s question can be given with MEMORY. Do not give information about previous executions.'''
    inputFormat = f'''\
A JSON object that contains this field:
    - The resulting data from your execution. Marked as "{DATA}".

FORMAT
```json
{{
    "{DATA}": any
}}
```

[EXAMPLE]
Supose you are asked to embed column "answer1" from this object:
```json
{json.dumps({
    'name': ['Pablo', 'María'],
    'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
}, indent=2)} 
```

And you performed the operation, whose result is <<result>>. Then, this tool input should be:
```json
{{
    "{DATA}": <<result>>
}}
```
[/EXAMPLE]
'''
    outputType = str(dict[str, any])

    @classmethod
    def _areValidKeys(cls, keys: list):
        if len(keys) != len(cls.KEYS):
            return False
        for key in keys:
            if not(key in cls.KEYS): return False
        return True
    
    @classmethod
    def _isValidInput(cls, input):
        if not isinstance(input, dict):
            return False
        
        inputKeys = list(input.keys())
        return cls._areValidKeys(inputKeys)

    def exec(self, input):
        if isinstance(input, str):
            try: input = json.loads(input)
            except: raise Exception(f'{input} is not a valid input for {self.name}.')
        if not EmbedderFauxTool._isValidInput(input):
            raise Exception(f'{input} is not a valid input for {self.name}.')
        return input[EmbedderFauxTool.DATA]