import pandas as pd
import numpy as np
import nltk
nltk.download('punkt')
from nltk.tokenize import word_tokenize
from V5NvidiaAgent.modules.tools.dictionary_operations.filter.data_schema.enums import DataType

from dateutil.parser import parse

DATA_TYPE_2_STATISTIC = {
    DataType.CATEGORICAL: ('Cardinality', 'Null Rate', 'Values', 'Entropy'),
    DataType.TEXTUAL: ('Cardinality', 'Null Rate', '(Minimum String Length, Max String Length)', 'Entropy'),
    DataType.NUMERICAL: ('Cardinality', 'Null Rate', '(Minimum, Maximum)', 'Distributional Skew'),
    DataType.TEMPORAL: ('Cardinality', 'Null Rate', '(Minimum Date, Maximum Date)', 'Distributional Skew')
}

def getStatistics(data: list, dataType: DataType):
    '''
    Devuelve la estadística (S) para la distribución:

        S = (cardinalidad, null_rate, bounds/value_range, skew/entropy)

    '''

    dirtyData = pd.Series(data)
    cleanData = pd.Series(data).dropna()

    if(dataType == DataType.CATEGORICAL):
        cleanData = cleanData.astype(str)
    elif(dataType == DataType.NUMERICAL):
        cleanData = cleanData.astype(float)
    elif(dataType == DataType.TEMPORAL):
        cleanData = cleanData.astype(str)
        cleanData = cleanData.apply(lambda elem: parse(elem))
    elif(dataType == DataType.TEXTUAL):
        cleanData = cleanData.astype(str)

    return dict(zip(DATA_TYPE_2_STATISTIC[dataType], (
        _getCardinality(cleanData),                     # * Cardinalidad.
        _getNullRate(dirtyData),                        # * Null Rate.
        _getRangeMeasurement(cleanData, dataType),      # * Bounds (límites superior e inferior), categorías o longitud del texto.
        _getDistributionMeasurement(cleanData, dataType)
    )))

def _getCardinality(data: list):
    '''
    Calcula la cardinalidad de los datos que se le pasan (los datos, claro está, deberían ser una lista/serie).
    '''
    try:
        return len(pd.Series(data).unique())
    except Exception as e:
        print(e)
        raise e

def _getNullRate(data: list):
    '''
    Calcula el porcentaje de datos nulos en $data$.
    '''

    nullNumber = len(data) - len(pd.Series(data).dropna())
    return nullNumber / len(data)

def _getRangeMeasurement(data: list, dataType: DataType):

    if dataType == DataType.NUMERICAL:
        return _getNumericalRange(data)
    elif dataType == DataType.TEMPORAL:
        return _getTemporalRange(data)
    elif dataType == DataType.CATEGORICAL:
        return _getCategoricalRange(data)
    elif dataType == DataType.TEXTUAL:
        return _getTextualRange(data)

def _getNumericalRange(data: list):
    transformedData = pd.Series(data).astype(np.float64)
    if(len(transformedData) == 0):
        return 'Empty Column'
    return (min(transformedData), max(transformedData))

def _getTemporalRange(data: list):
    transformedData = pd.Series(data)
    if(len(transformedData) == 0):
        return 'Empty Column'
    return (min(transformedData), max(transformedData))

def _getCategoricalRange(data: list):
    return pd.Series(data).unique()
    
def _getTextualRange(data: list):
    # TODO: revisar para un rango de longitudes en lugar de todas las longitudes.
    
    thisData = list(data)
    
    if(len(thisData) == 0):
        return []
    
    lengths = [len(thisData[i]) for i in range(len(thisData))]
    return min(lengths), max(lengths)

def _getDistributionMeasurement(data: list, dataType: DataType):
    if dataType == DataType.NUMERICAL:
        return _getDistributionSkew(data)
    elif dataType == DataType.TEMPORAL:
        return _getDistributionSkew(pd.Series(data).apply(lambda elem: int(elem.timestamp())))
    elif dataType == DataType.CATEGORICAL:
        return _getCategoricalEntropy(data)
    elif dataType == DataType.TEXTUAL:
        return _getTextualEntropyFullCorpus(data)
    
def _getDistributionSkew(data: list):
    '''
    Asimetría de Pearson.
    https://en.wikipedia.org/wiki/Standard_deviation

    Teniendo variables discreatas aleatorias:

    - media = (1 / N) * sum(x_i, i = 1...N)

    - desviacion_tipica = sqrt(
        (1 / N) * sum(
            (x_i - media) ^ 2, 
            i = 1...N
        ),
    )

    - Supongamos que data está ordenado:

    mediana: valor intermedio si es impar o la media aritmética de los dos valores intermedios si es par.

    - skew = 3 * (media - mediana) / desviacion_tipica

    Hay varias formas de calcular la asimetría (la de Pearson es una forma relativamente simple), pero, en este caso, se usa el skew() de Pandas (https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.skew.html).
    '''
    dataSeries = pd.Series(data)
    return dataSeries.skew()

def _getCategoricalEntropy(data: list):
    '''
    Calcula la entropía de un conjunto de variables categóricas (la información que proporciona). A mayor entropía, mayor información (debido a que hay menos certeza en el conjunto).

    - Sea X = {x_1, x_2, ..., x_n} el conjunto de variables categóricas.
    
    - Sea D la data (podría ser, por ejemplo, 42 x_1, 3 x_2, 90 x_n, etc.).

    - H(X) = sum(
        p(x) * log(1 / p(x), 2),
        x in X
    )

    siendo p(x) la probabilidad de la variable x.
    
    Cuanto más grande es p(x), más se aproxima 1 / p(x) a 1, por lo que el logaritmo se aproxima a 0 (esta variable ofrece poca información). Por otro lado, cuando más pequeño es p(x), 1 / p(x) tiende a infinito, por lo que el logaritmo crece (la variable es muy informativa).
    '''
    import math

    dataSeries = pd.Series(data)
    
    # * Alternativa a...
    '''
    categories = dataSeries.unique()
    probs = []
    for i in range(len(categories)):
        probs[i] = data.count(categories[i]) / len(data)
    '''
    probs = dataSeries.value_counts(normalize=True)

    return sum([
        prob * math.log2(1 / prob)
        for prob in probs
    ])

def _getTextualEntropyFullCorpus(data: list):
    '''
    Calcula la entropía de un Corpus (conjunto de textos como podrían ser capítulos de un libro, respuestas a una pregunta, etc.) como si fuera un único texto. Para ello:

        1. Aplana el texto.
        2. Pasa todas las palabras a minúsculas.
        3. Hace el conteo de palabras y halla las probabilidades.
        4. Calcula la entropía como si estas fueran categorías.
    '''

    words_per_text = [word_tokenize(str(text)) for text in data]
    plainedCorpus = [word for text in words_per_text for word in text]
    lowerCorpus = [word.lower() for word in plainedCorpus]
    return _getCategoricalEntropy(lowerCorpus)