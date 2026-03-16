from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.Syllables.toolsData.SyllableCounterData import *
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector
from V5NvidiaAgent.modules.tools.NLP.Syllables.calculations.syllable_count import getEachSyllableCount
from V5NvidiaAgent.modules.tools.NLP.Syllables.calculations.text_diff import get_texts_difficulty, _get_text_difficulty


class DF_SyllableCounter(KeysBasedInputTool):

    KEYS = [DATAFRAME, COLUMNS] = [TOOL_DATAFRAME, TOOL_COLUMNS]

    name = TOOL_NAME
    description = TOOL_DESCRIPTION
    inputFormat = TOOL_INPUT_FORMAT
    outputType = TOOL_OUTPUT_TYPE


    @classmethod
    def countColSyllables(cls, texts: list[str], langs: list[str]) -> list[int]:
        return getEachSyllableCount(texts, langs)


    @classmethod
    def getSyllablesColumn(cls, column: str) -> str:
        return f'{column}::syllables'
    

    @classmethod
    def getTextDifficultyColumn(cls, column: str) -> str:
        return f'{column}::readability'
    

    @classmethod
    def _syllablesAlreadyCounted(cls, df: pd.DataFrame, column: str) -> bool:
        column = cls.getSyllablesColumn(column)
        if not column in df.columns: return False
        for elem in df[column]:
            if not isinstance(elem, int): return False
        return True
    
    
    @classmethod
    def _difficultyAlreadyDetected(cls, df: pd.DataFrame, column: str) -> bool:
        column = cls.getTextDifficultyColumn(column)
        if not column in df.columns: return False
        for elem in df[column]:
            if not isinstance(elem, float): return False
        return True

    
    @classmethod
    def getTextsDifficulty(cls, texts: list[str], syllablesCount: list[int] | None = None):
        if syllablesCount is None:
            langs = LanguageDetector.detectLanguagesNotAppended(texts)
            syllablesCount = cls.countColSyllables(texts, langs)
        return [_get_text_difficulty(texts[i], syllablesCount[i]) for i in range(len(texts))]


    @classmethod
    def getDFDifficulty(cls, dfLike: pd.DataFrame | object, columns: list[str]) -> pd.DataFrame:
        df = pd.DataFrame(dfLike)
        df = cls.countSyllables(df, columns)
        for col in columns:
            if not cls._difficultyAlreadyDetected(df, col):
                syllablesCounts = df[cls.getSyllablesColumn(col)].to_list()
                key = cls.getTextDifficultyColumn(col)
                df[key] = cls.getTextsDifficulty(df[col].to_list(), syllablesCounts)
        return df


    @classmethod
    def countSyllables(cls, dfLike: pd.DataFrame | object, columns: list[str]) -> pd.DataFrame:
        df = cls._convertToDataFrame(dfLike)
        dfLike = LanguageDetector.detectLanguages(dfLike, columns)
        for col in columns:
            if not cls._syllablesAlreadyCounted(df, col):
                langs = list(dfLike[LanguageDetector.getLangISOKey(col)])
                values = list(dfLike[col])
                key = cls.getSyllablesColumn(col)
                df[key] = cls.countColSyllables(values, langs)
        return df
    

    @classmethod
    def getSyllablesAndDiff(cls, dfLike: pd.DataFrame | object, columns: list[str]) -> pd.DataFrame:
        df = cls.countSyllables(dfLike, columns)
        df = cls.getDFDifficulty(df, columns)
        return df


    def exec(self, input):
        parsedInput = DF_SyllableCounter._parseInput(input)
        df = DF_SyllableCounter._convertToDataFrame(parsedInput[DF_SyllableCounter.DATAFRAME])
        columns = parsedInput[DF_SyllableCounter.COLUMNS]
        return DF_SyllableCounter.getSyllablesAndDiff(df, columns)