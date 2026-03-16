import pandas as pd

import V5NvidiaAgent.modules.tools.NLP.Subjectivity.tool_data.SubjectivityMeasurerData as smd
import V5NvidiaAgent.modules.tools.NLP.Subjectivity.calculations.subjectivity as calculations
from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class DF_SubjectivityMeasurer(KeysBasedInputTool):

    KEYS = [DATAFRAME, COLUMNS, INCLUDE_CAT] = [smd.DATAFRAME, smd.COLUMNS, smd.INCLUDE_CATEGORIES]

    name = smd.NAME
    description = smd.DESCRIPTION
    inputFormat = smd.INPUT_FORMAT
    outputType = smd.TOOL_OUTPUT_TYPE


    @classmethod
    def getNumericalSubjectivityKey(cls, column: str):
        return smd.getNumericMeasureKey(column)
    
    
    @classmethod
    def getCategoricalSubjectivityKey(cls, column: str):
        return smd.getCategoricMeasureKey(column)
    
    
    @classmethod
    def _isNumericallyDetected(cls, df: pd.DataFrame, column: str):
        key = cls.getNumericalSubjectivityKey(column)
        if key not in df.columns: return False
        for elem in df[key]:
            if not(isinstance(elem, float) and (
                0 <= elem and elem <= 1
            )):
                return False
        return True
    

    @classmethod
    def _isCategoricallyDetected(cls, df: pd.DataFrame, column: str):
        key = cls.getCategoricalSubjectivityKey(column)
        if key not in df.columns: return False
        for elem in df[key]:
            try:
                calculations.Subjetivity.parse(elem)
            except calculations.Subjetivity.NotValidCategoryException:
                return False
        return True


    @classmethod
    def isAlreadyDetected(cls, df: pd.DataFrame | object, column: str, withCat: bool) -> bool:
        return cls._isNumericallyDetected(df, column) and (not withCat or cls._isCategoricallyDetected(df, column))


    @classmethod
    def _measureColumnSubjectivity(cls, df: pd.DataFrame, column: str, includeCategories: bool) -> pd.DataFrame:
        subjectivity = calculations.getSubjectivity(df[column].to_list(), includeCategories)
        if not includeCategories:
            return pd.DataFrame({
                cls.getNumericalSubjectivityKey(column): subjectivity
            })
        else:
            return pd.DataFrame({
                cls.getNumericalSubjectivityKey(column): [numSub for numSub, _ in subjectivity],
                cls.getCategoricalSubjectivityKey(column): [str(catSub) for _, catSub in subjectivity]
            })


    @classmethod
    def float2cat(cls, numericalSubjectivity: float) -> str:
        return str(calculations.Subjetivity.getCategory(numericalSubjectivity))


    @classmethod
    def measureSubjectivity(cls, df: pd.DataFrame | object, columns: list[str], includeCategories: bool = True):
        df = cls._convertToDataFrame(df)
        for column in columns:
            if not cls.isAlreadyDetected(df, column, includeCategories):
                toAppend = cls._measureColumnSubjectivity(df, column, includeCategories)
                for col in toAppend.columns:
                    df[col] = toAppend[col].to_list()
        return df

    
    @classmethod
    def measureSubjectivityNotAppend(cls, texts: list[str]) -> list[float]:
        key = 'key'
        df = pd.DataFrame({key: texts})
        measureCol = cls.getNumericalSubjectivityKey(key)
        return cls.measureSubjectivity(df, [key], False)[measureCol].to_list()


    def exec(self, input):
        parsedInput = DF_SubjectivityMeasurer._parseInput(input)
        df = DF_SubjectivityMeasurer._convertToDataFrame(parsedInput[DF_SubjectivityMeasurer.DATAFRAME])
        columns = parsedInput[DF_SubjectivityMeasurer.COLUMNS]
        includeCats = parsedInput[DF_SubjectivityMeasurer.INCLUDE_CAT]
        return DF_SubjectivityMeasurer.measureSubjectivity(df, columns, includeCats)