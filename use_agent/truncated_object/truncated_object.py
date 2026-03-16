import json, math
import pandas as pd

from abc import ABC, abstractmethod


_DEFAULT_LENGTH: int = 10


class TruncatedObject(ABC):


    _value: any = None
    _strRep: str = None


    @abstractmethod
    def _setStrRep(self) -> None:
        pass


    def getValue(self):
        return self._value


    def __str__(self):
        return self._strRep