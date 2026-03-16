from truncated_object.truncated_object import TruncatedObject

class TruncatedPrimitive(TruncatedObject):

    def __init__(self, primitive: any):
        self._value = primitive
        self._setStrRep()

    
    def _setStrRep(self):
        value = self._value
        self._strRep = str(value)


class TruncatedString(TruncatedObject):

    _repLen: int = 100


    def __init__(self, string: str):
        self._value = string
        self._setStrRep()


    def _setStrRep(self) -> None:
        value = self.getValue()
        if len(value) <= self._repLen: 
            self._strRep = value
        else:
            self._strRep = value[:self._repLen] + " ..."