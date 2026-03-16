import math
import pandas as pd

from truncated_object.truncated_object import TruncatedObject, _DEFAULT_LENGTH
from truncated_object.types.truncated_dict import TruncatedDictionary


class TruncatedDataFrame(TruncatedObject):

    _repLen: int = None


    def __init__(self, dictionary: dict[list] | list[dict], _repLen: int = _DEFAULT_LENGTH): 
        self._setValue(dictionary)
        self._setRepLen(_repLen)
        self._setStrRep()
    

    @classmethod
    def _isDictionaryDF(cls, dictionary: dict) -> bool:
        values = list(dictionary.values())
        
        if not isinstance(values[0], list):
            return False
        
        firstLen = len(values[0])

        for value in values[1:]:
            if not isinstance(value, list): return False
            if len(value) != firstLen: return False

        return True
    

    @classmethod
    def _isListDF(cls, listObj: list[dict]) -> bool:
        if not isinstance(listObj[0], dict): return False
        firstKeys = listObj[0].keys()
        for elem in listObj[1:]:
            if not isinstance(elem, dict): return False
            if set(firstKeys) != set(elem.keys()):
                return False
        return True
    

    @classmethod
    def isDF(cls, obj: object) -> bool:
        if isinstance(obj, pd.DataFrame): return True
        if isinstance(obj, dict): return cls._isDictionaryDF(obj)
        elif isinstance(obj, list): return cls._isListDF(obj)
        return False


    def _setValue(self, obj: object):
        if not TruncatedDataFrame.isDF(obj):
            raise Exception(f'{obj} is not a valid DataFrame object.')
        self._value = pd.DataFrame(obj)


    def _setRepLen(self, _repLen: int):
        if _repLen <= 0: raise Exception(f'{_repLen} is not a valid representation length.')
        self._repLen = _repLen

    
    def _setStrRep(self):
        dictValue = self._value.to_dict(orient='records')
        representation: str = None
        if len(dictValue) <= self._repLen:
            representation = self._getCompleteRepr()
        else:
            representation = self._getTruncatedRepr()
        self._strRep = representation
    

    def _getCompleteRepr(self) -> str:
        indent = '\t'
        separator = (", \n" + f"{indent}")

        value: pd.DataFrame = self._value
        valueAsRecords: list[dict] = value.to_dict(orient='records')

        elems = [(value.index[i], valueAsRecords[i]) for i in range(len(valueAsRecords))]

        elemsAsStr = separator.join([f'{index}: {str(TruncatedDictionary(elem)).replace('\n', f'\n{indent}')}' for index, elem in elems])

        return f'''{{
{indent}{elemsAsStr}    
}}\
'''
    

    def _getTruncatedRepr(self) -> str: 
        indent = '\t'
        separator = (", \n" + f"{indent}")

        value: pd.DataFrame = self._value
        valueAsRecords: list[dict] = value.to_dict(orient='records')

        firstHalfRange = range(math.ceil(self._repLen / 2))
        secondHalfRange = range(-math.floor(self._repLen / 2) + 1, 0)

        firstHalf = [(value.index[i], valueAsRecords[i]) for i in firstHalfRange]
        firstHalfStr = separator.join([f'{index}: {str(TruncatedDictionary({key: elem[key] for key in elem.keys()}))}'.replace('\n', f'\n{indent}') for index, elem in firstHalf])

        secondHalf = [(value.index[i], valueAsRecords[i]) for i in secondHalfRange]
        secondHalfStr = separator.join([f'{index}: {str(TruncatedDictionary({key: elem[key] for key in elem.keys()}))}'.replace('\n', f'\n{indent}') for index, elem in secondHalf])

        return f'''{{
{indent}{firstHalfStr}
{indent}...
{indent}{secondHalfStr}
}}\
'''
        