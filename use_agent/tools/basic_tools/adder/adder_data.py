import json

KEYS = [NUMBER1, NUMBER2] = ['number1', 'number2']

NAME = 'Natural Number Adder'

DESCRIPTION = f'''\
Use this tool in order to add two natural numbers. It will return another natural number, corresponding \
to the addition of the input numbers.
'''
    
INPUT_FORMAT = f'''\
A JSON object that contains two fields:

    - A natural number, marked as "{NUMBER1}".
    - A natural number, marked as "{NUMBER2}".

[FORMAT]
```json
{json.dumps({
    NUMBER1: str(int),
    NUMBER2: str(int)
}, indent = 2)}
```
[/FORMAT]

[EXAMPLE]

    [INPUT]
    ```json
    {json.dumps({
        NUMBER1: 10,
        NUMBER2: 20
    }, indent=2)}
    ```json
    [/INPUT]

    [OUTPUT]
    {30}
    [/OUTPUT]

[/EXAMPLE]
'''