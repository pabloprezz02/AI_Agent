import json
from modules.tools.tool import FauxTool

class OnlyTextFauxTool(FauxTool):

    KEYS = [TEXTUAL_RESPONSE, DATA] = ['textual_response', 'data']

    description = f'''Use if answer to User\'s question can be given with MEMORY. In that case, include the answer in the input. Do not give information about previous executions.'''
    
    inputFormat = f'''\
A JSON object containing this fields:

    - A string with the textual answer. Even if no textual answer is needed, at least answer with a brief (non-technical) text in the same language as the original question. Marked as "{TEXTUAL_RESPONSE}".
    - If required, data that answers the question. If it does not contain data, its value is []. Marked as "{DATA}".
    
FORMAT:
```json
{{
    "{TEXTUAL_RESPONSE}": str,
    "{DATA}": object
}}
```

EXAMPLE FOR QUESTION "Detect language of column responses":
```json
{
    json.dumps({
        TEXTUAL_RESPONSE: "Sure! Here are responses and their languages:",
        DATA: {
            "responses": ["I do not like him", "I love this movie"], 
            "language": ["en", "en"]
        }
    }, indent=2)
}
```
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
        if not OnlyTextFauxTool._isValidInput(input):
            raise Exception(f'{input} is not a valid input for {self.name}.')
        
        OTFT = OnlyTextFauxTool
        textualResponse = input[OTFT.TEXTUAL_RESPONSE]
        data = input[OTFT.DATA]
        return f'{textualResponse}\n{data}'