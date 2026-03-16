import json
import pandas as pd
from V5NvidiaAgent.modules.tools.tool import Tool, KeysBasedInputTool
from V5NvidiaAgent.modules.serialization.default_serializer import default_serialize, serializeJSON
from V5NvidiaAgent.memory.memory_item.factory.memory_item_factory import MemoryItem, MemoryItemFactory


ITERATION_OUTPUT_FIELD = "<<ITERATION_DATA>>"
EXTRACT = "<<EXTRACT>>"


class _InitialDataTool(Tool):
    name = 'Initial Data Tool'
    description = 'This tool was used to insert initial data into memory. You cannot use this tool since it is external, but you can use its response.'
    inputFormat = json.dumps(None)
    outputType = str(any)

    def exec(self, input):
        return input
    

class _PreviousExecutionTool(KeysBasedInputTool):

    KEYS = [PROMPT, RESPONSE] = ['prompt', 'response']

    name = 'Previous Execution'
    description = 'This tools represents previous executions of this agent. These include the prompt the agent was asked and its response.'
    inputFormat = json.dumps(None)
    outputType = str(dict)

    def exec(self, input):
        parsedInput = _PreviousExecutionTool._parseInput(input)
        return parsedInput


class _MemoryItem:

    _FIELDS = [_USED_TOOL, _USED_TO, _OUTPUT] = ['Used tool', 'Used to', 'Tool response']


    def __init__(self, usedTool: Tool, usedTo: str, toolResponse: any) -> None:
        self._usedTool = usedTool
        self._usedTo = usedTo
        self._output = MemoryItemFactory.getMemoryItem(toolResponse)
        pd.set_option('display.max_columns', None)
        pd.set_option('display.max_rows', 10)
        pd.set_option('display.min_rows', 10)


    def getOutput(self):
        return self._output.getValue()
    
    
    def getToolName(self) -> str:
        return self._usedTool.name
    
    
    def getToolPurpose(self) -> str:
        return self._usedTo
    

    def toString(self) -> str:
        indent = '\t'
        return f'''
- {_MemoryItem._USED_TOOL}: {self._usedTool.name}
- {_MemoryItem._USED_TO}: {self._usedTo}
- {_MemoryItem._OUTPUT}: 
{indent}{str(self._output).replace('\n', f'\n{indent}')}
'''
    

    @classmethod
    def _asJSON(cls, object: any) -> str:
        try: return json.dumps({key: cls._parseObject(object[key]) for key in object.keys()})
        except:
            try: return json.dumps(object)
            except: return str(object)    


    @classmethod
    def _asDF(cls, object: any) -> str:
        try: return str(pd.DataFrame(object))
        except: return cls._asJSON(object)


    @classmethod
    def _parseObject(cls, object: any) -> str:
        try:
            return serializeJSON(object).replace('\\n', '\n')
        except:
            return default_serialize(object)
        


class AgentMemory:

    _USED_TOOLS_KEYS = [_TOOL_NAME, _USED_TO] = ['tool_name', 'used_to']
    _PREV_EXECUTIONS_KEYS = [_QUESTION, _USED_TOOLS, _RESPONSE] = ['question', 'used_tools', 'response']


    def __init__(self, initialData: any = None):
        self._memory: list[_MemoryItem] = []
        if initialData is not None:
            self.pushIntoMemory(_InitialDataTool(), 'Used to initialize the initial data. This tool represents a previous step, it can\'t be used anymore.', initialData)


    def pushIntoMemory(self, usedTool: Tool, usedTo: str, toolResponse: any):
        newItem = _MemoryItem(usedTool, usedTo, toolResponse)
        self._memory.append(newItem)


    def __len__(self):
        return len(self._memory)


    def __getitem__(self, key: int) -> _MemoryItem:
        return self._memory[key]


    def getIterationsAsString(self, iterationRef: str = 'ITERATION') -> str:
        iterationsAsStr = ''
        elements = [self[i].toString().replace('\n', '\n\t') for i in range(len(self))]
        for i in range(len(self)):
           iterationsAsStr += f'''
[{iterationRef} {i}]
{elements[i]}
[/{iterationRef} {i}]
'''
        return iterationsAsStr


    def toString(self, iterationRef: str = 'ITERATION') -> str:
        if len(self) == 0: return '<EMPTY>'
        return f'''\
[MEMORY]
{self.getIterationsAsString(iterationRef)}
[/MEMORY]
'''


    @classmethod
    def isIterationOutputField(cls, value) -> bool:
        '''
        Devuelve un booleano indicando si el valor es de la forma
        {
            "<<ITERATION_DATA>>": i
        }
        para poder parsearlo.
        '''
        if isinstance(value, str):
            try:
                parsedValue = json.loads(value)
                if isinstance(parsedValue, dict): value = parsedValue
            except:
                pass

        if isinstance(value, dict) and len(value.keys()) == 1 and list(value.keys())[0] == ITERATION_OUTPUT_FIELD:
            return True
        elif (isinstance(value, dict) and len(value.keys()) == 2 and 
            ITERATION_OUTPUT_FIELD in value.keys() and
            EXTRACT in value.keys()):
            return True
        return False


    def getIterationFromInput(self, input):
        if not isinstance(input, dict): raise Exception()

        if len(self) == 0:
            return input

        iteration = input[ITERATION_OUTPUT_FIELD]
        iterationOutput = self[iteration].getOutput()
        if len(input.keys()) == 1: return iterationOutput
        else:
            try:
                field = input[EXTRACT]
                return iterationOutput[field]
            except:
                return iterationOutput


    def placeIterDataIntoInput(self, input: any):
        if not (isinstance(input, dict) or isinstance(input, list)):
            return input
        if AgentMemory.isIterationOutputField(input):
            return self.getIterationFromInput(input)
        if isinstance(input, dict):
            inputCopy = input.copy()
            for key in inputCopy.keys():
                inputCopy[key] = self.placeIterDataIntoInput(inputCopy[key])
            return inputCopy
        if isinstance(input, list):
            return [
                self.placeIterDataIntoInput(elem) for elem in input
            ]


    @classmethod
    def getExecutionSummary(cls, prompt: str, usedTools: list[dict], finalAnswer: any):
        return {
            AgentMemory._QUESTION: prompt,
            AgentMemory._USED_TOOLS: usedTools,
            AgentMemory._RESPONSE: finalAnswer
        }


    def summarize(self, prompt: str, finalAnswer: any):
        '''
        Devuelve un objeto, a forma de resumen de la ejecución, con el prompt, las herramientas
        usadas para responderlo, y la respuesta final que dio el agente.
        '''
        usedTools = []
        for item in self._memory:
            usedTools.append({
                AgentMemory._TOOL_NAME: item.getToolName(),
                AgentMemory._USED_TO: item.getToolPurpose() 
            })
        return AgentMemory.getExecutionSummary(prompt, usedTools, finalAnswer)

