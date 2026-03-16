import json
import pandas as pd

from V5NvidiaAgent.modules.tools.tool import FauxTool, Tool
from V5NvidiaAgent.modules.tools.NLP.BadWords.BadWordsCalculations import BadWordCalculator
from V5NvidiaAgent.modules.tools.NLP.WordCount.WordCountAnalyzer import WordCountAnalyzer
from V5NvidiaAgent.modules.tools.NLP.SentimentAnalysis.dfSentAnalysis import DF_Like_SentimentAnalyzer 
from V5NvidiaAgent.modules.tools.NLP.Languages.languageDetector import LanguageDetector
from V5NvidiaAgent.modules.tools.NLP.Languages.translator import DFTranslator
from V5NvidiaAgent.modules.tools.NLP.Syllables.syllablesCounter import DF_SyllableCounter
from V5NvidiaAgent.modules.tools.NLP.Subjectivity.SubjectivityMeasurer import DF_SubjectivityMeasurer
from V5NvidiaAgent.modules.tools.NLP.Normalizer.TextNormalizer import DF_TextNormalizer
from V5NvidiaAgent.modules.tools.text_generation.TextGenator import SeeFullData
from V5NvidiaAgent.modules.tools.AgentTool.AgentTool import AgentTool


class NLPFauxTool(FauxTool):

    KEYS = [DATA] = ['data']

    description = f'''Use this tool if you've already made the asked analysis or the answer to User\'s question can be given with MEMORY. Do not give information about previous executions.'''
    
    inputFormat = f'''\
The analyzed data.

FORMAT
```json
{{
    "{DATA}": DataFrame | dict | any
}}
```

[EXAMPLE]
```json
{json.dumps({
    DATA: {
        'name': ['Pablo', 'María'],
        'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
        'answer1::sentiment': ['POSITIVE', 'NEUTRAL']
    }
}, indent=2)}
```
[/EXAMPLE]
'''
    outputType = str(dict[str, any])

    @classmethod
    def _areValidKeys(cls, keys: list):
        if len(keys) != len(cls.KEYS):
            return False
        for key in keys:
            if not(key in cls.KEYS): return False
        return True
    
    @classmethod
    def _isValidInput(cls, input):
        if not isinstance(input, dict):
            return False
        
        inputKeys = list(input.keys())
        return cls._areValidKeys(inputKeys)

    def exec(self, input):
        if isinstance(input, str):
            try: input = json.loads(input)
            except: raise Exception(f'{input} is not a valid input for {self.name}.')
        if not NLPFauxTool._isValidInput(input):
            raise Exception(f'{input} is not a valid input for {self.name}.')
        return input[NLPFauxTool.DATA]



class NLPAgent(AgentTool):

    KEYS = [PROMPT, DATA] = [AgentTool.PROMPT, AgentTool.DATA]

    tools: dict[str, Tool] = {
        # * PROCESAMIENTO DEL LENGUAJE NATURAL
    # * IDIOMAS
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
        # * Embedding
    }

    name = 'NLP_Agent'

    description = f'''\
You can use any this tool for any of these calculations: \
''' + '\n\t'.join([tool.description for tool in tools.values()])  + '''
Do not use it for anything else.
Be explicit with your question (say what columns you want to analyze, what you want it to answer, ...), and consider that the agent can't perform any calculation apart from the previously mentioned.
'''
    
    inputFormat = f''' \
A JSON object that contains these fields:

    - A natural language query with the explanation of the operation/s you want to perform. Marked as "{PROMPT}".
    - The data where you want to perform the operations. Marked as "{DATA}".

In the natural language query specify what calculations have to be done.

FORMAT
```json
{{
    "{DATA}": DataFrame | any,
    "{PROMPT}": str 
}}
```

[EXAMPLE]
```json
{json.dumps({
    DATA: {
        'name': ['Pablo', 'María'],
        'answer1': ['Ojalá el Aston Martin corra en 2026.', 'Ojalá Max gane en 2025'],
        'answer2': ['Qué ganas de terminar el trabajo de fin de grado.', 'No quiero llegar a 4º de carrera.']
    },
    PROMPT: 'I need you to perform sentiment analysis and measure subjectivity on column "answer1". Be precise and return the resulting object.' 
}, indent=2)}
```
[/EXAMPLE]
'''
    
    outputType = 'DataFrame | any'
    

    def __init__(self) -> None:
        # * COMODÍN
        tools = NLPAgent.tools
        tools[SeeFullData.name] = SeeFullData()
        super().__init__(NLPAgent.tools, NLPFauxTool())