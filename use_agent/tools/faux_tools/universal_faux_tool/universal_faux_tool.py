import json

from V5NvidiaAgent.modules.tools.tool import KeyBasedFauxTool

class UniversalFauxTool(KeyBasedFauxTool):

    KEYS = [RESPONSE] = ['response']
    
    description = f'''Use if answer to User\'s question can be given with MEMORY. In that case, include the answer in the input. Do not give information about previous executions.'''

    inputFormat = f'''\
A JSON object that contains a unique field ("{RESPONSE}") with the final answer of the analysis.

[FORMAT]
```json
{{
    "{RESPONSE}": any
}}
```
[/FORMAT]

[EXAMPLE]

    [QUESTION]
        What is 500 + 1000?
    [/QUESTION]

    [INPUT]
        {json.dumps({
            RESPONSE: 1500
        }, indent=2).replace('\n', '\n\t')}
    [/INPUT]

[/EXAMPLE]
'''
    
    def exec(self, input):
        cls = UniversalFauxTool
        input = cls._parseInput(input)
        return input[cls.RESPONSE]