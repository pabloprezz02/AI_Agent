import sys

from V5NvidiaAgent.modules.tools.tool import Tool, FauxTool
from V5NvidiaAgent.queryAgent import queryAgent, ToolSelection
from V5NvidiaAgent.memory.agentMemory import AgentMemory
from V5NvidiaAgent.memory.external_memory.externalAgentMemory import ExternalAgentMemory


MAX_ITERATIONS = 15

class MaxIterationsException(Exception):
    def __init__(self, maxIterations: int) -> None:
        super().__init__(f'The agent achieved {maxIterations} iterations, which is the maximum allowed. Please, try again.')


def execCore(question, tools: dict[str, Tool], fauxTool: FauxTool, initialData: any = None, previousExecutions: any = None, printResults: bool = False, returnMemory: bool = False):
    '''
    Initializes agent core:
        1. Memory initialization.
        2. Faux Tool appended to Tools Repertoire.
        3. Core execution.
    '''
    coreMemory = ExternalAgentMemory(initialData=initialData, previousExecutions=previousExecutions)
    tools = tools.copy()
    tools[FauxTool.name] = fauxTool
    coreTools = tools
    return agentCore(question, coreMemory, coreTools, printResults, maxIterations=None, returnMemory=returnMemory)


def agentCore(question, 
              memory: AgentMemory, 
              tools: dict[str, Tool], 
              printResults: bool = False,
              maxIterations: int | None = None,
              iteration: int = 0,
              returnMemory: bool = False):
    
    if maxIterations is not None and iteration >= maxIterations:
        raise MaxIterationsException(maxIterations)
    
    if printResults:
        sys.stderr.write(f'\n######################################## MEMORY ########################################\n\n{memory.toString()}\n')
    
    toolSelection: ToolSelection = queryAgent(question, memory.toString(), tools, printPrompt=printResults)
    if printResults:
        sys.stderr.write(toolSelection.toString())

    tool: Tool = toolSelection.getTool()
    toolInput = memory.placeIterDataIntoInput(toolSelection.getToolInput())
    toolOutput = tool.exec(toolInput)

    if isinstance(tool, FauxTool):
        finalAnswer = toolOutput
        if returnMemory: return (finalAnswer, memory.summarize(question, finalAnswer))
        return finalAnswer
    else:
        memory.pushIntoMemory(tool, toolSelection.getToolPurpose(), toolOutput)
        return agentCore(question, memory, tools, printResults, maxIterations, iteration + 1, returnMemory)