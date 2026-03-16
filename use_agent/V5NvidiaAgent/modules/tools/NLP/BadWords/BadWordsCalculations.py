from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool
from V5NvidiaAgent.modules.tools.NLP.BadWords.data import BadWordsCalculationsData as bwc
from V5NvidiaAgent.modules.tools.NLP.BadWords.data.BadWordsCalculationsData import CalculationType

class BadWordCalculator(KeysBasedInputTool):
    KEYS = [DICT_LIKE, COLUMNS, CALCULATION, NUM_WORDS] = [bwc.TOOL_DICTIONARY, bwc.TOOL_COLS, bwc.TOOL_CALCULATION, bwc.TOOL_NUM_WORDS]

    name = bwc.TOOL_NAME
    description = bwc.TOOL_DESCRIPTION
    inputFormat = bwc.TOOL_INPUT_FORMAT
    outputType = bwc.TOOL_OUTPUT_TYPE

    @classmethod
    def calculate(cls, dictLike: any, columns: list[str], calculation: CalculationType, numWords: int = 10):
        return calculation.execute(dictLike, columns, numWords)
    
    def exec(self, input):
        parsedInput = BadWordCalculator._parseInput(input)
        dictLike = BadWordCalculator._convertToDataFrame(parsedInput[BadWordCalculator.DICT_LIKE])
        columns = parsedInput[BadWordCalculator.COLUMNS]
        calculation = CalculationType.parse(parsedInput[BadWordCalculator.CALCULATION])
        numWords = parsedInput[BadWordCalculator.NUM_WORDS]
        if numWords is None: numWords = 10
        return BadWordCalculator.calculate(dictLike, columns, calculation, numWords)
    