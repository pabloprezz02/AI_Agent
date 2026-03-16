import pandas as pd
import time

from wordcloud import WordCloud

from modules.tools.NLP.FrequencyMeasure.text_measures.wordFrequency import getWordsOccurrences
from modules.tools.NLP.Normalizer.TextNormalizer import normalizeTexts


def normalizeTexts(texts: list[str]) -> list[str]:
    t0 = time.time()
    normalized = normalizeTexts(texts, remStopWords=True)
    t1 = time.time()
    return normalized


def getWordCloud(texts: list[str], normalize: bool = True, shape: tuple[int, int] = (800, 400), backgroundColor: str = 'white', maxWords: int = 100) -> WordCloud:
    if normalize: texts = normalizeTexts(texts)
    occurrences = getWordsOccurrences(texts)
    occurrences = pd.Series(occurrences).sort_values(ascending=False)[:maxWords]
    wordCloud = WordCloud(width=shape[0], height=shape[1], background_color=backgroundColor).generate_from_frequencies(occurrences)
    return wordCloud