import math

from truncated_object.truncated_object import TruncatedObject, _DEFAULT_LENGTH


class TruncatedList(TruncatedObject):

    _repLen: int
    

    def __init__(self, listObject: list, _repLen: int = _DEFAULT_LENGTH):
        self._value = listObject
        self._setRepLen(_repLen)
        self._setStrRep()


    def _setRepLen(self, _repLen: int):
        if _repLen <= 0: raise Exception(f'{_repLen} is not a valid representation length.')
        self._repLen = _repLen


    def _setStrRep(self):
        listValue = list(self._value)
        representation: str = None
        if len(listValue) <= self._repLen:
            representation = self._getCompleteRepr(listValue)
        else:
            representation = self._getTruncatedRepr(listValue)
        self._strRep = representation


    def _getCompleteRepr(self, listObject: list) -> str:
        indent = '\t'
        separator = (", \n" + f"{indent}")

        elemsStr = separator.join([str(elem).replace('\n', f'\n{indent}') for elem in listObject])

        return f'''[
{indent}{elemsStr}
]\
'''


    def _getTruncatedRepr(self, listObject: list) -> str:
        indent = '\t'
        separator = (", \n" + f"{indent}")

        firstHalf = listObject[: math.ceil(self._repLen / 2)]
        firstHalfStr = separator.join([str(elem).replace('\n', f'\n{indent}') for elem in firstHalf])
        secondHalf = listObject[-math.floor(self._repLen / 2) + 1: ]
        secondHalfStr = separator.join([str(elem).replace('\n', f'\n{indent}') for elem in secondHalf])
        return f'''[
{indent}{firstHalfStr}
{indent}...
{indent}{secondHalfStr}
]\
'''
