import pandas as pd
import numpy as np
from dateutil.parser import parse
from V5NvidiaAgent.modules.tools.dictionary_operations.filter.data_schema.enums import DataType

def isCategorical(data: list, threshold: float = 0.5):
    '''
    Para que sean categóricos tiene que tener un porcentaje de únicos, al menos, $threshold$. Por ejemplo, si tenemos:
        
        - 100 datos
        - threshold = 0.1
        ------------------
        100 * 0.1 = 10 --> tiene que haber 10 valores únicos o menos.

    '''

    dataAsSeries = pd.Series(data)
    return len(dataAsSeries.unique()) < int(threshold * len(dataAsSeries.dropna()))

def isNumeric(data: list):
    try:
        pd.Series(data).astype(np.float64)
        return True
    except:
        return False
    
def isTemporal(data: list):
    try:
        for elem in pd.Series(data):
            parse(elem)
        return True
    except:
        return False

def isTextual(data: list):
    
    try:
        pd.Series(data).astype(str)
        return True
    except:
        return False
    

def getDataType(data: list):

    cleanData = pd.Series(data).dropna().astype(str)

    try:
        if isNumeric(cleanData): return DataType.NUMERICAL
        if isTemporal(cleanData): return DataType.TEMPORAL
        if isCategorical(cleanData): return DataType.CATEGORICAL
        if isTextual(cleanData): return DataType.TEXTUAL
    except:
        raise Exception('El tipo de datos de la columna no es válido.')
    