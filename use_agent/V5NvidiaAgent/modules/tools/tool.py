import json
import pandas as pd
from abc import ABC, abstractmethod


class Tool(ABC):

    DESCRIPTION_KEYS = [NAME, DESC, INPUT_FORMAT, OUTPUT_TYPE] = ['tool_name', 'tool_description', 'tool_input_format', 'output_type']

    name: str = None
    description: str = None
    inputFormat: str = None
    outputType: str = None

    @classmethod
    def getDescription(cls) -> dict:

        if (cls.name is None) or (cls.description is None) or (cls.inputFormat is None):
            raise Exception(f'You have to provide a name, a description and an input format at class definition ({type(cls).__name__}).')

        return {
            cls.NAME: cls.name,
            cls.DESC: cls.description,
            cls.INPUT_FORMAT: cls.inputFormat,
            cls.OUTPUT_TYPE: cls.outputType
        }
    
    @classmethod
    def getDescriptionString(cls) -> str:
        nameToWrite = '\n\t'.join(cls.name.split('\n'))
        descriptionToWrite = '\n\t'.join(cls.description.split('\n'))
        inputFormatToWrite = '\n\t'.join(cls.inputFormat.split('\n'))
        return f'''\
[TOOL]
    [Tool name]
    {nameToWrite}
    [/Tool name]

    [Tool description]
    {descriptionToWrite}
    [/Tool description]

    [Input format]
    {inputFormatToWrite}
    [/Input format]
[/TOOL]
'''

    
    @classmethod
    def _convertToDataFrame(cls, object: any) -> pd.DataFrame:
        try:
            return pd.DataFrame(object)
        except:
            try:
                return pd.DataFrame([object])
            except:
                raise Exception(f'{object} cannot be converted to DataFrame.')


    @abstractmethod
    def exec(self, input):
        pass


class KeysBasedInputTool(Tool):
    '''
    Tool con la peculiaridad de que, como input, necesita un JSON con unas determinadas claves.
    (Muchas herramientas reciben este formato, así que vi bien hacerla como subclase para no repetir código).
    '''

    KEYS: list = None

    @classmethod
    def _areValidKeys(cls, keys: list):
        return set(cls.KEYS) == set(keys)

    @classmethod
    def _isValidInput(cls, input):
        if not isinstance(input, dict):
            return False
        inputKeys = list(input.keys())
        return cls._areValidKeys(inputKeys)
    
    @classmethod
    def _parseInput(cls, input):
        notValidExc = Exception(f'{input} is not a valid input for {cls.name}.')
        inputCopy = input
        if isinstance(inputCopy, str):
            try: inputCopy = json.loads(inputCopy)
            except: raise notValidExc
        if not cls._isValidInput(inputCopy):
            raise notValidExc
        inputCopy: dict = inputCopy.copy() 
        return inputCopy
        
    
class FauxTool(Tool):
    name = 'Generate Final Answer'
    description = 'Use if answer to User\'s question can be given with MEMORY. In that case, include the answer in the input.'


class KeyBasedFauxTool(FauxTool):
    KEYS: list = None

    @classmethod
    def _areValidKeys(cls, keys: list):
        return set(cls.KEYS) == set(keys)

    @classmethod
    def _isValidInput(cls, input):
        if not isinstance(input, dict):
            return False
        inputKeys = list(input.keys())
        return cls._areValidKeys(inputKeys)
    
    @classmethod
    def _parseInput(cls, input):
        notValidExc = Exception(f'{input} is not a valid input for {cls.name}.')
        inputCopy = input
        if isinstance(inputCopy, str):
            try: inputCopy = json.loads(inputCopy)
            except: raise notValidExc
        if not cls._isValidInput(inputCopy):
            raise notValidExc
        inputCopy: dict = inputCopy.copy() 
        return inputCopy