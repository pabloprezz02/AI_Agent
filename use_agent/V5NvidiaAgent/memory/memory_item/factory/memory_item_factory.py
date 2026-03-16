from truncated_object.truncated_factory import *

from V5NvidiaAgent.memory.memory_item.memory_item import MemoryItem
from V5NvidiaAgent.memory.memory_item.types.df_memory_item.df_memory_item import DataFrameMemoryItem
from V5NvidiaAgent.memory.memory_item.types.dict_memory_item.dict_memory_item import DictMemoryItem
from V5NvidiaAgent.memory.memory_item.types.list_memory_item.list_memory_item import ListMemoryItem
from V5NvidiaAgent.memory.memory_item.types.primitive_memory_item.primitive_memory_item import PrimitiveMemoryItem, StringMemoryItem


class MemoryItemFactory:

    @classmethod
    def getMemoryItem(cls, obj: any) -> MemoryItem:
        truncatedObj = TruncatedFactory.getTruncated(obj)
        truncatedRep = str(truncatedObj)
        truncatedType = type(truncatedObj)

        if truncatedType is TruncatedDataFrame: return DataFrameMemoryItem(obj, truncatedRep)
        if truncatedType is TruncatedDictionary: return DictMemoryItem(obj, truncatedRep)
        if truncatedType is TruncatedList: return ListMemoryItem(obj, truncatedRep)
        if truncatedType is TruncatedPrimitive: return PrimitiveMemoryItem(obj, truncatedRep)
        if truncatedType is TruncatedString: return StringMemoryItem(obj, truncatedRep)

        raise Exception(f'The object is no valid.')
    

def main():
    objects = [
        {'a': list(range(100)), 'b': list(range(200, 300))},
        {'a': list(range(10)), 'b': list(range(20, 30))},
        {'a': list(range(200)), 'b': [4, 5, 6]},
        'Hello, World!',
        90.2,
        list(range(500))
    ]

    for i in range(len(objects)):
        memItem = MemoryItemFactory.getMemoryItem(objects[i])
        print(f'### {i} ###')
        print(type(memItem).__name__)
        print(str(memItem) + '\n\n')



if __name__ == '__main__':
    main()