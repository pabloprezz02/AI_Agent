import pandas as pd

from nltk.tokenize import sent_tokenize
from enum import Enum
from textblob import TextBlob


class Subjetivity(Enum):
    SUBJECTIVE = 'subjective'
    OBJECTIVE = 'objective'

    class NotValidMeasureException(Exception):
        def __init__(self, measure: float) -> None:
            super().__init__(f'{measure} is not a valid subjectivity measure. It should be a value between 0 and 1.')

    class NotValidCategoryException(Exception):
        def __init__(self, category: str) -> None:
            super().__init__(f'{category} is not a valid Subjectivity category.')

    @classmethod
    def getCategory(cls, measure: float):
        measure = max(0.0, measure)
        measure = min(1.0, measure)
        return cls.SUBJECTIVE if measure >= 0.5 else cls.OBJECTIVE
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def parse(cls, asStr: str):
        for elem in cls:
            if elem.value == asStr:
                return elem
        raise cls.NotValidCategoryException(asStr)


def _getTextSubjectivity(text: str) -> tuple[float, Subjetivity]:
    if not text:
        textBlobMeasure = 0.0
    else:
        subjetivities = [TextBlob(sent).subjectivity for sent in sent_tokenize(text)]
        subjetivities = pd.Series([ subj if isinstance(subj, float) else 0.0 for subj in subjetivities])
        textBlobMeasure = 0.0
        if(len(subjetivities) > 0):
            textBlobMeasure = float(subjetivities.sum() / len(subjetivities))
    return (textBlobMeasure, Subjetivity.getCategory(textBlobMeasure))


def getSubjectivity(texts: list[str] | str, includeCategory: bool = True) -> list[tuple[float, Subjetivity]] | list[float]:
    if isinstance(texts, str):
        texts = [texts]
    
    subjectivities = [_getTextSubjectivity(text) for text in texts]
    if includeCategory:
        return subjectivities
    else:
        return [measure for measure, _ in subjectivities]

    