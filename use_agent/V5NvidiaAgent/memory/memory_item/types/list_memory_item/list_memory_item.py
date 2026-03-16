import pandas as pd

from V5NvidiaAgent.memory.memory_item.memory_item import MemoryItem
from truncated_object.index import TruncatedList


class ListMemoryItem(MemoryItem):
    
    def __str__(self):
        superStr = super().__str__()
        return superStr + '\n' + '\n'.join(self._getInfo())


    def _getInfo(self) -> list[str]:
        listObj: list = self.getValue()
        return [
            f'Length: {len(listObj)}'
        ]
    

def main():
    listObj = [i for i in range(100)]
    obj = TruncatedList(listObj)
    print(ListMemoryItem(listObj, str(obj)))


if __name__ == '__main__':
    main()