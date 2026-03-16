import pandas as pd

from V5NvidiaAgent.memory.memory_item.memory_item import MemoryItem
from truncated_object.index import TruncatedDataFrame


class DataFrameMemoryItem(MemoryItem):

    truncated_object: TruncatedDataFrame = None

    def __init__(self, obj, truncated_rep):
        super().__init__(obj, truncated_rep)

    
    def __str__(self):
        superStr = super().__str__()
        return superStr + '\n' + '\n'.join(self._getInfo())

    def _getInfo(self) -> list[str]:
        df: pd.DataFrame = self.getValue()
        return [
            f'Columns: {df.columns.to_list()}',
            f'Shape: {df.shape}'
        ]
    

def main():
    df = pd.DataFrame({'a': list(range(100)), 'b': list(range(200, 300))})
    truncObj: TruncatedDataFrame = TruncatedDataFrame(df)
    print(DataFrameMemoryItem(df, str(truncObj)))


if __name__ == '__main__':
    main()