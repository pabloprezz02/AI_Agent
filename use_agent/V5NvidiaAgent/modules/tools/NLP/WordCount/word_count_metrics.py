import pandas as pd

from V5NvidiaAgent.modules.tools.NLP.Normalizer.TextNormalizer import normalizeTexts, word_tokenize

METRICS_KEYS = [TW, TDW, AWC, ADWC, LD] = ['Total word count', 'Total different words', 'Average word count', "Average different words count", "Lexical Diversity"]


def getAllMetrics(corpus: list[str]):
    normalizedCorpus = normalizeTexts(corpus, remStopWords=True)
    wordsPerText = [word_tokenize(text) for text in normalizedCorpus]

    totalWords = int(pd.Series([len(textWords) for textWords in wordsPerText]).sum())
    totalDifferentWords = len(set([word for text in wordsPerText for word in text]))
    averageWordsPerText = totalWords / len(corpus)
    averageDifferentWords = totalDifferentWords / len(corpus)
    
    return {
        TW: totalWords,
        TDW: totalDifferentWords,
        AWC: averageWordsPerText,
        ADWC: averageDifferentWords,
        LD: totalDifferentWords / totalWords
    }
        