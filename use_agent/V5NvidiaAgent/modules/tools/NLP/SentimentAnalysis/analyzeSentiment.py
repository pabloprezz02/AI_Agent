import nltk
import asyncio
import pandas as pd

nltk.download('vader_lexicon')
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.tokenize import sent_tokenize, word_tokenize

from V5NvidiaAgent.modules.tools.NLP.Languages.language_parsing import translate, Language

[POSITIVE, NEGATIVE, NEUTRAL] = ['positive', 'negative', 'neutral']

POSITIVE_THRESHOLD = 0.05
NEGATIVE_THRESHOLD = -0.05

def categorize(punct: float, includeNeutrals: bool = False):
    if includeNeutrals:
        if punct < NEGATIVE_THRESHOLD: return NEGATIVE
        if punct > POSITIVE_THRESHOLD: return POSITIVE
        return NEUTRAL
    else:
        return POSITIVE if punct > 0 else NEGATIVE
    
def _getHighestPolarityScore(scores, includeNeutrals: bool = False):
    [neutral, negative, positive] = ['neu', 'neg', 'pos']
    neuScore = scores[neutral]
    posScore = scores[positive]
    negScore = scores[negative]
    
    if includeNeutrals:
        if neuScore > max([negScore, posScore]): return NEUTRAL
    
    if posScore >= negScore: return POSITIVE
    return NEGATIVE

def analyzeText(text: str, neutrals: bool = False, analyzer: SentimentIntensityAnalyzer | None = None):

    if analyzer is None:
        analyzer = SentimentIntensityAnalyzer()

    # * Versión 1
    textLines = sent_tokenize(text)
    sentimentSum = 0.0

    for line in textLines:
        polarityScores = analyzer.polarity_scores(line)
        compound = polarityScores['compound']
        sentimentSum += compound
    
    if len(textLines) == 0:
        sentimentMean = 0.0
    else:
        sentimentMean = sentimentSum / len(textLines)
    return (categorize(sentimentMean, neutrals), sentimentMean)


def analyzeStringList(strList: list[str], neutrals: bool = False):
    analyzer = SentimentIntensityAnalyzer()
    return [analyzeText(text, neutrals, analyzer) for text in strList]


def getCategoryKey(column: str):
    return f'{column}::sentiment'


def getMeasureKey(column: str):
    return f'{column}::sentiment_measure'


def analyzeAndAppend(obj, column: str, includeMeasure: bool = False, neutrals: bool = True):
    try:
        objectAsDF = pd.DataFrame(obj)
        sentiments = analyzeStringList(list(objectAsDF[column]), neutrals)
        objectAsDF[getCategoryKey(column)] = [sentiment for sentiment, _ in sentiments]
        if includeMeasure: objectAsDF[getMeasureKey(column)] = [measure for _, measure in sentiments]
        return objectAsDF
    except Exception as e:
        raise e
    
