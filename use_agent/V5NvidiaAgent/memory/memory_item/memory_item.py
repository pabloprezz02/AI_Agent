import pandas as pd
import json, math

from abc import ABC, abstractmethod
from truncated_object.truncated_object import TruncatedObject
from truncated_object.truncated_factory import TruncatedFactory


class MemoryItem():

    _obj: any
    _truncatedRep: str

    def __init__(self, obj: any, truncatedRep: str):
        self._obj = obj
        self._truncatedRep = truncatedRep


    def getValue(self):
        return self._obj


    def __str__(self):        
        return f'''\
{self._truncatedRep}    

Data Type: {type(self.getValue()).__name__}\
'''



def main():
    obj = {'a': list(range(100)), 'b': list(range(200, 300))}
    print(MemoryItem(obj))


if __name__ == '__main__':
    main()