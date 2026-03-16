import json
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.queryLLM.llm import LLM_Client

class TextGenerator(KeysBasedInputTool):

    KEYS = [QUERY] = ['query']

    name = 'Text Generator'
    description = '''Use this tool if you want to generate text to answer a simple query.\
It will always return a string. This tool has a lower priority, so use it only if necessary.'''
    inputFormat = f'''\
A JSON object that contains a natural language query (marked as "{QUERY}").

FORMAT
```json
{{
    "{QUERY}": str
}}
```

EXAMPLE
```json
{json.dumps({
    QUERY: "Tell me 20 phrases extracted from Don Quijote de la Mancha."
}, indent=2)}
```
'''
    
    def exec(self, input):
        parsedInput = TextGenerator._parseInput(input)
        return LLM_Client.getInstance().query(f'''\
You are an agent tasked with generating text to answer a natural language question. In this case, the question is:
[QUESTION]
"{parsedInput[TextGenerator.QUERY]}"
[/QUESTION]
Your answer has to be an string. It will be analyzed with educational purpose (for example, if you are asked to write \
bad words, it is to detect them afterwards).
''')
    

class SeeFullData(KeysBasedInputTool):

    KEYS = [DATA, QUERY, TO_JSON] = ['data', 'query', 'to_data_frame']

    name = 'Full Data Operations'
    description = f'''\
Use this tool if you cannot perform an operation without seeing full content of some data. \
This tool is much slower, so use it only if necessary and with the lowest possible amount of data. If you can perform an operation with other tool, choose the other one. \
'''
    inputFormat = f'''\
A JSON that contains these fields:

    - The data that is necessary to see completely. Marked as "{DATA}"-
    - A natural language query with the instructions of what you want to perform on data. Marked as "{QUERY}".
    - A boolean that indicates if you want the final answer to be a DataFrame. Marked as "{TO_JSON}".

[FORMAT]
```json
{{
    "{DATA}": any,
    "{QUERY}": str,
    "{TO_JSON}: bool
}}
```
[/FORMAT]

[EXAMPLE]
```json
{json.dumps(
    {
        DATA: {
            "user": ['Pablo', 'Paula'],
            'date_of_birth': ['02/11/2002', '29/12/2003'],
            "answer": ['Hello world!', 'Oh my God']
        },
        QUERY: 'Get date_of_birth with format mm/dd/aaaa and make a brief summary of responses.',
        TO_JSON: False
    }, indent=2, ensure_ascii=True
)}
```
[/EXAMPLE]
'''
    
    outputType = str(any)

    @classmethod
    def makeQuestion(cls, data: any, question: str, toJson: bool):
        query = f'''\
You are an agent tasked to answer this question:

[QUESTION]
{question}
[/QUESTION]

Given this data:

[DATA]
{cls._parseData(data)}
[/DATA]

Your response has to be only the answer to the question.
Always use temperature 0.0.
'''

        if toJson:
            query += 'Your answer has to be a JSON object convertible to Pandas DataFrame.'
            return pd.DataFrame(LLM_Client.getInstance().queryJSON(query))
        else:
            return LLM_Client.getInstance().query(query)
        
    @classmethod
    def _parseData(cls, data):
        if isinstance(data, pd.DataFrame):
            return json.dumps(data.to_dict(orient='records'), indent=2)
        try:
            return json.dumps(data, indent=2)
        except:
            return str(data)


    def exec(self, input):
        parsedInput = SeeFullData._parseInput(input)
        data = parsedInput[SeeFullData.DATA]
        query = parsedInput[SeeFullData.QUERY]
        toJSON = parsedInput[SeeFullData.TO_JSON]
        return SeeFullData.makeQuestion(data, query, toJSON)