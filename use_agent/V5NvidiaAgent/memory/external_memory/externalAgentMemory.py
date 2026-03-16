import json
import math
import pandas as pd
from abc import ABC, abstractmethod

from V5NvidiaAgent.memory.agentMemory import AgentMemory, ITERATION_OUTPUT_FIELD, EXTRACT, MemoryItem, MemoryItemFactory
from V5NvidiaAgent.modules.serialization.default_serializer import default_serialize, serializeJSON

PREVIOUS_EXECUTIONS_OUTPUT_FIELD = "<<PREVIOUS_EXECUTION_RESPONSE>>"



class _PreviousExecution:

    _KEYS = [_PROMPT, _USED_TOOLS, _RESPONSE] = ['Prompt', 'Used Tools', 'Response']

    def __init__(self, question: str, usedTools: list, response: any, count: int) -> None:
        self._question = question
        self._usedTools = usedTools
        self._response = MemoryItemFactory.getMemoryItem(response)
        self.count = count


    @classmethod
    def _isOrientRecords(cls, object):
        if not isinstance(object, list):
            return False
        
        if not isinstance(object[0], dict): return False
        firstKeys = object[0].keys()
        for elem in object[1:]:
            if not isinstance(elem, dict):
                return False
            if elem.keys() != firstKeys:
                return False
        return True


    @classmethod
    def _parseResponse(cls, response):
        if isinstance(response, dict):
            return {
                key: cls._parseResponse(response[key]) for key in response.keys()
            }
        try:
            if cls._isOrientRecords(response):
                return pd.DataFrame(response)
            return response
        except:
            return response


    def _getUsedTools(self):
        usedTools = [
            f'{usedTool[ExternalAgentMemory._TOOL_NAME]}: {usedTool[ExternalAgentMemory._USED_TO]}' 
            for usedTool in self._usedTools
        ]
        return '\n\t -'.join(usedTools)
        
    
    def _getResponse(self):
        return str(self._response)
        

    def getOutput(self):
        return self._response.getValue()
        

    def __str__(self) -> str:
        response = self._getResponse().replace('\n', '\n\t')
        return f'''
- {_PreviousExecution._PROMPT}: "{self._question}"
- {_PreviousExecution._USED_TOOLS}: 
\n{self._getUsedTools()}
- {_PreviousExecution._RESPONSE}:
[RESPONSE]
{response}
[/RESPONSE]
'''


class ExternalAgentMemory(AgentMemory):

    _EXECUTION_COUNT_KEY = 'count'


    def __init__(self, initialData: any = None, previousExecutions: any = None):
        super().__init__(initialData)
        if previousExecutions:
            self._externalMemory = [
                ExternalAgentMemory._getAsPreviousExecution(previousExecution) for previousExecution in previousExecutions
            ]
        else:
            self._externalMemory = []


    @classmethod
    def _getAsPreviousExecution(cls, object: any):
        try:
            if isinstance(object, str):
                try:
                    object = json.loads(object)
                except:
                    object = dict(object)
            if not isinstance(object, dict): raise Exception()
            return _PreviousExecution(
                object[ExternalAgentMemory._QUESTION],
                object[ExternalAgentMemory._USED_TOOLS],
                object[ExternalAgentMemory._RESPONSE],
                object[ExternalAgentMemory._EXECUTION_COUNT_KEY] if ExternalAgentMemory._EXECUTION_COUNT_KEY in object else 0
            )
        except:
            raise Exception(f'{object} is not a valid representation of a previous execution.')
        

    @classmethod
    def _prevExecution2ValidObject(cls, prevExec: _PreviousExecution):
        executionSummary = cls.getExecutionSummary(
            prompt=prevExec._question,
            usedTools=prevExec._usedTools,
            finalAnswer=prevExec._response
        )
        executionSummary[cls._EXECUTION_COUNT_KEY] = prevExec.count
        return executionSummary


    @classmethod
    def isPrevExecutionField(cls, value) -> bool:
        '''
        Devuelve un booleano indicando si el valor es de la forma
        {
            "<<PREVIOUS_EXECUTION_DATA>>": i
        }
        para poder parsearlo.
        '''
        if isinstance(value, str):
            try:
                parsedValue = json.loads(value)
                if isinstance(parsedValue, dict): value = parsedValue
            except:
                pass

        if isinstance(value, dict) and len(value.keys()) == 1 and PREVIOUS_EXECUTIONS_OUTPUT_FIELD in value.keys():
            return True
        elif (isinstance(value, dict) and len(value.keys()) == 2 and 
            PREVIOUS_EXECUTIONS_OUTPUT_FIELD in value.keys() and
            EXTRACT in value.keys()):
            return True
        return False


    def getExecutionFromInput(self, input):
        if not isinstance(input, dict): raise Exception()

        if self._externalMemory == []:
            return input
        externalMemory: list[_PreviousExecution] = self._externalMemory

        execution = input[PREVIOUS_EXECUTIONS_OUTPUT_FIELD]
        executionOutput = externalMemory[execution].getOutput()
        externalMemory[execution].count += 1
        if len(input.keys()) == 1: return executionOutput
        else:
            try:
                field = input[EXTRACT]
                return executionOutput[field]
            except:
                return executionOutput


    def _placePrevExecutionDataIntoInput(self, input: any):        
        if not (isinstance(input, dict) or isinstance(input, list)):
            return input
        if ExternalAgentMemory.isPrevExecutionField(input):
            return self.getExecutionFromInput(input)
        if isinstance(input, dict):
            inputCopy = input.copy()
            for key in inputCopy.keys():
                inputCopy[key] = self._placePrevExecutionDataIntoInput(inputCopy[key])
            return inputCopy
        if isinstance(input, list):
            return [
                self._placePrevExecutionDataIntoInput(elem) for elem in input
            ]
        

    def placeIterDataIntoInput(self, input: any):
        input = super().placeIterDataIntoInput(input)
        return self._placePrevExecutionDataIntoInput(input)


    def _getPreviousExecutionsStr(self, executionRef: str = 'EXECUTION') -> str:
        if self._externalMemory == []: return ''

        elements = [str(elem).replace('\n', '\n\t') for elem in self._externalMemory]
        asStr = ''
        for i in range(len(self._externalMemory)):
            asStr += f'''\n
[{executionRef} {i}]
{elements[i]}
[{executionRef} {i}]
'''
        return asStr


    def toString(self, iterationRef: str = 'ITERATION') -> str:
        if self._externalMemory == []:
            return super().toString()
        executions = self._getPreviousExecutionsStr()
        iterations = self.getIterationsAsString(iterationRef)
        return f'''\
[MEMORY]

[EXECUTIONS]
{executions}
[/EXECUTIONS]

[ITERATIONS]
{iterations}
[/ITERATIONS]

[/MEMORY]
'''
        

    def getPreviousExecutionsSummary(self) -> list:
        if self._externalMemory == []:
            return []
        return [
            ExternalAgentMemory._prevExecution2ValidObject(prevExec)
            for prevExec in self._externalMemory
        ]


    def addToExecutions(self, newSummary: dict):
        if(ExternalAgentMemory._EXECUTION_COUNT_KEY not in newSummary.keys()):
            newSummary[ExternalAgentMemory._EXECUTION_COUNT_KEY] = 0
        prevExecutions = self.getPreviousExecutionsSummary()
        return prevExecutions + [newSummary]


    def summarize(self, prompt: str, finalAnswer: any) -> list:
        lastExecution = super().summarize(prompt, finalAnswer)
        return self.addToExecutions(lastExecution)
    

class ExternalMemoryManager(ABC):

    COUNT_KEY = ExternalAgentMemory._EXECUTION_COUNT_KEY
    DEFAULT_MAX_MEMORY_SIZE: int = 10
    maxMemorySize: int = DEFAULT_MAX_MEMORY_SIZE


    @classmethod
    def _isValidSummary(cls, memorySummary: list[dict]):
        if not isinstance(memorySummary, list):
            return False
        
        for elem in memorySummary:
            if not isinstance(elem, dict):
                return False
            if cls.COUNT_KEY not in elem.keys():
                return False
        return True


    def summarizeMemory(self, memorySummary: list[dict]):
        EMM = ExternalMemoryManager
        if not EMM._isValidSummary(memorySummary):
            raise Exception(f'{memorySummary} is not a valid memory summary.')
        indexCountPairs = [(i, memorySummary[i][EMM.COUNT_KEY]) for i in range(len(memorySummary))]
        values = [(index, self.getValue(index, count, len(memorySummary))) for index, count in indexCountPairs]
        nHigher = EMM.getNHigher(values, self.maxMemorySize)
        return EMM._reduceMemory(memorySummary, nHigher)

    
    @classmethod
    def _isSorted(cls, listObj: list) -> bool:
        if len(listObj) == 0: return True
        previous = listObj[0]
        for elem in listObj[1:]:
            if previous > elem:
                return False
            previous = elem
        return True


    @classmethod
    def _reduceMemory(cls, memorySummary: list[dict], indexesToLeave: list[int]):
        if not cls._isSorted(indexesToLeave): raise Exception('Indexes should be sorted from lower to higher.')

        newMemory = [None] * len(indexesToLeave)
        for i in range(len(indexesToLeave)):
            index = indexesToLeave[i]
            newMemory[i] = memorySummary[index]
        return newMemory


    @classmethod
    def getNHigher(cls, indexesNValues: list[tuple[int, float]], n: int) -> list[int]:
        indexes = [index for index, _ in indexesNValues]
        values = [value for _, value in indexesNValues]
        asDF = pd.DataFrame({'index': indexes, 'values': values})
        asDF = asDF.sort_values(by='values', ascending=False)
        return asDF['index'][:n].sort_values().to_list()


    @abstractmethod
    def getValue(self, index: int, count: int, len: int) -> float:
        pass


class ExternalMemoryManagerImp(ExternalMemoryManager):

    def __init__(self, maxMemorySize: int = ExternalMemoryManager.DEFAULT_MAX_MEMORY_SIZE) -> None:
        super().__init__()
        self.maxMemorySize = maxMemorySize

    
    def getValue(self, index: int, count: int, len: int) -> float:
        if index >= len:
            raise Exception('Index cannot be higher than or equal to length.')
        
        if index == 0:
            # * Con esto evitamos que se quite la primera.
            return math.inf

        if index + 1 == len:
            # * Con esto, evitamos que se quite la última.
            return math.inf

        return ((1 / (1 - (index + 1) / len)) ** 2) * (count + 1)
    


def main():
    memory = [{
        {'count': 20 - i} for i in range(20)
    }]
    manager = ExternalMemoryManagerImp()
    manager.summarizeMemory(memory)


if __name__ == '__main__':
    main()