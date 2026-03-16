from V5NvidiaAgent.memory.memory_item.memory_item import MemoryItem
from truncated_object.index import TruncatedDictionary


class DictMemoryItem(MemoryItem):

    truncated_object: TruncatedDictionary = None


    def __init__(self, obj, truncatedRep):
        super().__init__(obj, truncatedRep)
    
    def __str__(self):
        superStr = super().__str__()
        return superStr + '\n' + '\n'.join(self._getInfo())


    def _getInfo(self) -> list[str]:
        dictObj: dict = self.getValue()
        return [
            f'Number of keys: {len(dictObj.keys())}',
            f'Keys: {dictObj.keys()}'
        ]
    

def main():
    dictionary = {i: f'{1 + i}' for i in range(100)}
    obj = TruncatedDictionary(dictionary)
    print(DictMemoryItem(dictionary, str(obj)))


if __name__ == '__main__':
    main()