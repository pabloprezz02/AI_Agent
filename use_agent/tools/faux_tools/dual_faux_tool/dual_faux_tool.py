import json

from V5NvidiaAgent.modules.tools.tool import KeyBasedFauxTool


class DualFauxTool(KeyBasedFauxTool):

    KEYS = [TEXT_RESPONSE, RESULT_DATA] = ['text_response', 'result_data']
    
    description = f'''Use if answer to User\'s question can be given with MEMORY. In that case, include the answer in the input. Do not give information about previous executions.'''

    inputFormat = f'''\
A JSON object that contains two fields:

    - A textual explanation of what the response contains, marked as "{TEXT_RESPONSE}".
    - A dataset with the result data of the analysis, marked as "{RESULT_DATA}".

[FORMAT]
```json
{{
    "{TEXT_RESPONSE}": str,
    "{RESULT_DATA}": any
}}
```
[/FORMAT]

[EXAMPLE]

    [QUESTION]
        Make a DataFrame with two rows and two columns.
    [/QUESTION]

    [INPUT]
        {json.dumps({
            TEXT_RESPONSE: "Here is the requested DataFrame, which contains two rows and two columns.",
            RESULT_DATA: json.dumps({
                'column1': ['x1,1', 'x2,1'] ,
                'column2': ['x1,2', 'x2,2'] 
            })
        }, indent=2).replace('\n', '\n\t')}
    [/INPUT]

[/EXAMPLE]
'''
    
    def exec(self, input):
        cls = DualFauxTool
        input = cls._parseInput(input)
        return input