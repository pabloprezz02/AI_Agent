import pandas as pd

from truncated_object.index import *


class TruncatedFactory:

    
    @classmethod
    def getTruncated(cls, obj: object) -> TruncatedObject:
        if TruncatedDataFrame.isDF(obj):
            asList = pd.DataFrame(obj).to_dict(orient='list')
            asList = {
                key: [cls.getTruncated(elem) for elem in asList[key]] for key in asList.keys()
            }
            return TruncatedDataFrame(asList)
        elif isinstance(obj, dict):
            return TruncatedDictionary({key: cls.getTruncated(obj[key]) for key in obj.keys()})
        elif isinstance(obj, list):
            return TruncatedList([cls.getTruncated(elem) for elem in obj])
        elif isinstance(obj, str):
            return TruncatedString(obj)
        else:
            return TruncatedPrimitive(obj)
        

class TruncatedCollection(TruncatedObject):

    def __init__(self, obj: any):
        super().__init__()