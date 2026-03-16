import json
from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool

class FieldsExtractor(KeysBasedInputTool):

    KEYS = [OBJECT, FIELDS] = ['object', 'fields']

    name = 'List and Dictionary Fields Extractor'
    description = f'''\
Use this tool if you want to extract fields from a dictionary (not a DataFrame) or a list.
If the object is a dictionary, fields have to be keys. If it is a list, fields have to be indexes.
'''
    inputFormat = f'''\
A JSON object that contains:

    - The object whose fields you want to extract. Marked as "{OBJECT}".
    - The fields (or field) you want to extract. Marked as "{FIELDS}".

If more than one field is specified, it will return, for each field "f", a pair:
```json
{{
    "f": object[f]
}}
```
But, if only one field is specified, it will return only object[f].

[FORMAT]
```json
{{
    "{OBJECT}": list | dict,
    "{FIELDS}": int | list[int] | str | list[str]
}}
```
[/FORMAT]

[EXAMPLE 1]
```json
{json.dumps({
    OBJECT: [i for i in range(10)],
    FIELDS: [2, 5, 7]
}, indent=2)}
```

returns: {[1, 4, 6]}.
[ /EXAMPLE 1]

[EXAMPLE 2]
```json
{json.dumps({
    OBJECT: {
        'name': 'Pablo',
        'works': ['TFG', 'IADJ']
    },
    FIELDS: 'works'
}, indent=2)}
```

returns: {['TFG', 'IADJ']}.
[ /EXAMPLE 2]
'''
    outputType = str(any)

    @classmethod
    def extractField(cls, object: list | dict, field: int | str):
        return object[field]
    
    @classmethod
    def extractFields(cls, object: list | dict, fields: list[int] | list[str]):
        return {
            field: object[field] for field in fields
        }
    
    @classmethod
    def extract(cls, object: list | dict, fields: int | list[int] | str | list[str]):
        if isinstance(fields, list):
            return cls.extractFields(object, fields)
        return cls.extractField(object, fields)
    

    def exec(self, input):
        parsedInput = FieldsExtractor._parseInput(input)
        object = parsedInput[FieldsExtractor.OBJECT]
        fields = parsedInput[FieldsExtractor.FIELDS]
        return FieldsExtractor.extract(object, fields)