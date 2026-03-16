import pandas as pd

from V5NvidiaAgent.memory.memory_item.memory_item import MemoryItem
from truncated_object.index import TruncatedPrimitive, TruncatedString


class PrimitiveMemoryItem(MemoryItem):

    truncated_object: TruncatedPrimitive = None


class StringMemoryItem(MemoryItem):
    
    truncated_object: TruncatedString = None


    def __str__(self):
        superStr = super().__str__()
        return superStr + '\n' + '\n'.join(self._getInfo())
        

    def _getInfo(self) -> list[str]:
        strObj: str = self.getValue()
        return [
            f'String Length: {len(strObj)}'
        ]


def main():
    string = 'Hello, world!'
    obj = TruncatedString(string)
    print(StringMemoryItem(string, str(obj)))


if __name__ == '__main__':
    main()