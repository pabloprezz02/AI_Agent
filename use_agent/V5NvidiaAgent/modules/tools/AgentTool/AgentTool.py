from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool, Tool, FauxTool
from V5NvidiaAgent.agentCoreV5 import execCore


class UniversalFauxTool(FauxTool):

    description = 'Use this tool if answer to User\'s question can be given with MEMORY. You have to include here the answer to the question you were asked (including data).'
    inputFormat = 'Anything can be an input for this tool.'
    outputType = str(any)

    def exec(self, input):
        return input


class AgentTool(KeysBasedInputTool):

    tools: dict[str, Tool]
    fauxTool: FauxTool
    KEYS = [PROMPT, DATA] = ['prompt', 'initialData']

    def __init__(self, tools: dict[str, Tool], fauxTool: FauxTool | None = None) -> None:
        super().__init__()
        self.tools = tools
        self.fauxTool = fauxTool if fauxTool is not None else UniversalFauxTool()


    def exec(self, input):
        parsedInput = AgentTool._parseInput(input)
        prompt = parsedInput[AgentTool.PROMPT]
        initialData = parsedInput[AgentTool.DATA]
        return execCore(prompt, self.tools, self.fauxTool, initialData, None, True, False)