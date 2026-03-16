import pandas as pd
import math
from nltk.tokenize import word_tokenize, sent_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer


def getWordsPerText(corpus: list[str]) -> pd.DataFrame:
    '''
    Devuelve un DataFrame donde:
        - Cada fila es un texto (el índice dentro del argumento corpus).
        - Cada columna es una palabra dentro del texto.
        - Una celda (i, j) corresponde a las ocurrencias de la palabra j dentro del texto i.

    Ejemplo:
    corpus = ['hola mundo', 'hola paco'] -->
        - 0: {'hola': 1, 'mundo': 1, 'paco': 0}
        - 1: {'hola': 1, 'mundo': 0, 'paco': 1}
    '''

    try:
        vectorizer = CountVectorizer()
        results = vectorizer.fit_transform(corpus)
        occurrencesDF = pd.DataFrame(results.toarray(), columns=vectorizer.get_feature_names_out())
        return occurrencesDF
    except ValueError as e:
        return pd.DataFrame()


def getWordsOccurrences(corpus: list[str]):
    wordsPerText = getWordsPerText(corpus)
    return wordsPerText.sum(axis=0).to_dict()


def sortWordsByOccurrences(corpus: list[str]):
    wordOccurrences = getWordsOccurrences(corpus)
    return pd.Series(wordOccurrences).sort_values(ascending=False).to_dict()


def getMostCommonWords(corpus: list[str], numWords: int = 10):
    sortedWords = sortWordsByOccurrences(corpus)
    numWords = min(numWords, len(sortedWords))
    keys = list(sortedWords.keys())
    return {key: sortedWords[key] for key in keys[:numWords]}


def _TF_IDF(corpus: list[str]) -> pd.DataFrame:
    vectorizer = TfidfVectorizer()
    results = vectorizer.fit_transform(corpus)
    return pd.DataFrame(data=results.toarray(), columns=vectorizer.get_feature_names_out())


def TF_IDF(corpus: list[str], toDict: bool = True):
    '''
    TF-IDF: term frequency - inverse document frequency. Es una medida que se puede usar para saber cómo de importante es una palabra dentro de un texto que, a su vez, se encuentra dentro de un \
    corpus.

        - TF: Term Frequency --> la frecuencia de una palabra dentro de un determinado texto. Ocurrencias(w, d) / sum(Ocurrencias(v, d) para toda v)
        - IDF: Inverse Document Frequency --> intenta reducir el peso para palabras que se encuentran en muchos documentos. log(|D| / |d para d en D si Ocurrencias(w, d) > 0|)

    TF_IDF(w, d, D) ~> TF * IDF = (Ocurrencias(w, d) / sum(Ocurrencias(v, d) para toda v)) * log(|D| / |d para d en D si Ocurrencias(w, d) > 0|)
    
    Véase que 1 <= |D| / |d para d en D si w en d| (supongamos que toda palabra aparece, al menos, en un texto)

    Si una palabra aparece en un solo texto muchas veces... 
        1. TF aumenta.
        2. IDF aumenta porque el denominador disminuye.
    Si una palabra aparece en todos los textos:
        1. TF da igual.
        2. IDF disminuye porque disminuye el denominador (particularmente, se convierte en 0 porque log(1) = 0)
    Si una palabra aparece poco, pero solo en un texto:
        1. TF es pequeño.
        2. Pero |D| es alto, aunque no tanto como para aumentar mucho el logaritmo.
    '''
    tfIdfDF = _TF_IDF(corpus)
    return tfIdfDF if not toDict else tfIdfDF.to_dict(orient='records')


def getMetrics(corpus: list[str], numWords: int = 10):
    return {
        'most_common_words': getMostCommonWords(corpus, numWords),
        'tf_idf': TF_IDF(corpus, True)
    }