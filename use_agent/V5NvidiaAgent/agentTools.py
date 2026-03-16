from V5NvidiaAgent.modules.tools.tool import Tool, FauxTool

# * HERRAMIENTAS QUE EL AGENTE PUEDE USAR
from V5NvidiaAgent.modules.tools.dictionary_operations.filter.filter2 import Filter
from V5NvidiaAgent.modules.tools.dictionary_operations.extract.columnExtractor import ColumnExtractor
from V5NvidiaAgent.modules.tools.dictionary_operations.extract.fieldsExtractor import FieldsExtractor
from V5NvidiaAgent.modules.tools.dictionary_operations.sorter.DF_Sorter import DF_Sorter
from V5NvidiaAgent.modules.tools.dictionary_operations.filter.filter2 import Filter
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.dictionaryModifier import DataFrameCreator
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Rows.RowsExtractor import RowsExtractor
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Rows.RowsEliminator import RowsEliminator
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Rows.RowsAdder import RowsAdder
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Columns.ColumnsEliminator import ColumnsEliminator
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Columns.ColumnsRenamer import ColumnsRenamer
from V5NvidiaAgent.modules.tools.dictionary_operations.transform.Columns.ColumnsAdder import ColumnsAdder
from V5NvidiaAgent.modules.tools.dictionary_operations.cell_extractor.CellExtractor import CellExtractor, DataFrameCellExtractor
from V5NvidiaAgent.modules.tools.NLP.BadWords.BadWordsCalculations import BadWordCalculator
from V5NvidiaAgent.modules.tools.NLP.WordCount.WordCountAnalyzer import WordCountAnalyzer
from V5NvidiaAgent.modules.tools.NLP.SentimentAnalysis.dfSentAnalysis import DF_Like_SentimentAnalyzer 
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector
from V5NvidiaAgent.modules.tools.NLP.Languages.translator import DFTranslator
from V5NvidiaAgent.modules.tools.NLP.Syllables.syllablesCounter import DF_SyllableCounter
from V5NvidiaAgent.modules.tools.NLP.Subjectivity.SubjectivityMeasurer import DF_SubjectivityMeasurer
from V5NvidiaAgent.modules.tools.NLP.Normalizer.TextNormalizer import DF_TextNormalizer
from V5NvidiaAgent.modules.tools.text_generation.TextGenator import SeeFullData

from V5NvidiaAgent.modules.tools.NLP.NLP_Agent import NLPAgent
from V5NvidiaAgent.modules.tools.text_generation.TextGenator import SeeFullData
# * / HERRAMIENTAS QUE EL AGENTE PUEDE USAR


TOOLS_SIN_ANIDAR: dict[str, Tool] = {    
    # * DataFrame / Dictionary operations
    Filter.name: Filter(),
    DataFrameCreator.name: DataFrameCreator(),
    RowsExtractor.name: RowsExtractor(),
    RowsEliminator.name: RowsEliminator(),
    RowsAdder.name: RowsAdder(),
    ColumnExtractor.name: ColumnExtractor(),
    ColumnsEliminator.name: ColumnsEliminator(),
    ColumnsRenamer.name: ColumnsRenamer(),
    ColumnsAdder.name: ColumnsAdder(),
    FieldsExtractor.name: FieldsExtractor(),
    CellExtractor.name: CellExtractor(),
    DataFrameCellExtractor.name: DataFrameCellExtractor(),
    DF_Sorter.name: DF_Sorter(),

    # * NLP Tasks
    LanguageDetector.name: LanguageDetector(),
    DFTranslator.name: DFTranslator(),
    # * SENTIMIENTO Y SUBJETIVIDAD
    DF_Like_SentimentAnalyzer.name: DF_Like_SentimentAnalyzer(),
    DF_SubjectivityMeasurer.name: DF_SubjectivityMeasurer(),
    # * NORMALIZACIÓN, PALABRAS Y SÍLABAS
    DF_TextNormalizer.name: DF_TextNormalizer(),
    DF_SyllableCounter.name: DF_SyllableCounter(),
    WordCountAnalyzer.name: WordCountAnalyzer(),
    # * PALABROTAS
    BadWordCalculator.name: BadWordCalculator(),

    # * Call an LLM to see a full dataset.
    SeeFullData.name: SeeFullData()
}

DEFAULT_TOOLS: dict[str, Tool] = {
    # TODO: Mirar qué hacer con QueryDB.
    
    # * OPERACIONES SOBRE DICCIONARIOS / DATAFRAMES
    Filter.name: Filter(),
    DataFrameCreator.name: DataFrameCreator(),

    RowsExtractor.name: RowsExtractor(),
    RowsEliminator.name: RowsEliminator(),
    RowsAdder.name: RowsAdder(),
    ColumnExtractor.name: ColumnExtractor(),
    ColumnsEliminator.name: ColumnsEliminator(),
    ColumnsRenamer.name: ColumnsRenamer(),
    ColumnsAdder.name: ColumnsAdder(),

    FieldsExtractor.name: FieldsExtractor(),
    DF_Sorter.name: DF_Sorter(),

    # # * PROCESAMIENTO DEL LENGUAJE NATURAL
    NLPAgent.name: NLPAgent(),

    # * COMODÍN
    SeeFullData.name: SeeFullData()
}


def getInitialTools(fauxTool: FauxTool) -> dict[str, Tool]:
    initialTools = DEFAULT_TOOLS
    initialTools[fauxTool.name] = fauxTool
    return initialTools