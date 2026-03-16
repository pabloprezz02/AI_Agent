import json
import sys

from V5NvidiaAgent.modules.queryLLM.llm import LLM_Client
from V5NvidiaAgent.modules.tools.tool import Tool
from V5NvidiaAgent.memory.agentMemory import ITERATION_OUTPUT_FIELD
from V5NvidiaAgent.memory.external_memory.externalAgentMemory import PREVIOUS_EXECUTIONS_OUTPUT_FIELD, EXTRACT


LLM_OUTPUT_KEYS = [TOOL_NAME, TOOL_INPUT, TOOL_PURPOSE] = ['tool_name', 'tool_input', 'tool_purpose']
'''Keys that the object answered by the LLM must have.'''


def _getAgentPrompt(userQuestion: str, memoryAsStr: str, toolsDescription: str):

    return f'''
<>[INST]
You are a chatbot capable of using a variety of TOOLS to answer a data analytics question. Always use ITERATIONS to help select the TOOLS to be used.
    
{memoryAsStr}

[TOOLS]

{toolsDescription}

[/TOOLS]

You can reference the Tool Response from an [ITERATION]. For example, the Tool Response from [ITERATION] 5:
```json
{json.dumps({
    ITERATION_OUTPUT_FIELD: 5
}, indent=2)}
```

Besides, you can reference the Response of an [EXECUTION]. For example, for the Response of [EXECUTION] 2:
if 
```json
{json.dumps({
    PREVIOUS_EXECUTIONS_OUTPUT_FIELD: 2
})}
```

For both [EXECUTIONS] or [ITERATIONS], you can specify a field of their responses by placing "{EXTRACT}" as a key.
For example, for field "answer" of the Response from [EXECUTION] 2:
```json
{json.dumps({
    PREVIOUS_EXECUTIONS_OUTPUT_FIELD: 2,
    EXTRACT: 'answer'
})}
```
And for field "data" from Tool Response of [ITERATION] 3:
```json
{json.dumps({
    ITERATION_OUTPUT_FIELD: 2,
    EXTRACT: 'data'
})}
```

[ADDITIONAL_INSTRUCTIONS]
- [ITERATIONS] are short-term memory, whilst [EXECUTIONS] are long-term memory.
- [ITERATIONS] are much more important for choosing what to do than [EXECUTIONS].
- IMPORTANT: ALWAYS use [ITERATIONS] to decide the next tool to use.
- Try to answer using as least [ITERATIONS] as possible.
- If there are irrelevant columns or data, remove it as soon as you can.
- Don't write "{PREVIOUS_EXECUTIONS_OUTPUT_FIELD}" instead of "{ITERATION_OUTPUT_FIELD}" and vice versa.
- ALWAYS generate the final answer when you have enough data.
- If a Tool failed for a purpose, don't use the same tool again for a similar purpose.
- IMPORTANT: For large data, you will see a truncated visualization (specially for DataFrames). As a result, DO NOT ASSUME ANYTHING ABOUT THE DATA and use "{ITERATION_OUTPUT_FIELD}" and "{PREVIOUS_EXECUTIONS_OUTPUT_FIELD}" as much as possible.
- IMPORTANT: Truncated visualizations don't represent the full dataset. For example, maybe there is data in multiple languages that you cannot see in the shortened version.
- IMPORTANT: If you see that there are [ITERATION] loops (very similar iterations using the same tool and giving the same answer), generate the final answer asking the user to try again.
- IMPORTANT: Not every question needs data analysis. You can directly generate the final answer for questions that don't need to analyze data.
[/VERY IMPORTANT INSTRUCTIONS]

[CRITICAL DATA ASSUMPTION RULE]
NEVER infer global properties of the dataset from a truncated preview.
Before making assumptions about:
- languages
- categories
- unique values
- distributions

you MUST first use a tool to inspect the full dataset (e.g. unique values, column stats, or sampling).
If the data preview appears to contain only one language, DO NOT assume the dataset is monolingual. The preview may hide other languages.
[&CRITICAL DATA ASSUMPTION RULE]


ANSWER FORMAT
```json
{{
    "{TOOL_NAME}": str,
    "{TOOL_INPUT}": any,
    "{TOOL_PURPOSE}": str
}}
```

ANSWER EXAMPLE
```json
{json.dumps({
    TOOL_NAME: 'Number Adder',
    TOOL_INPUT: {
        'Number1': 15,
        'Number2': 10
    },
    TOOL_PURPOSE: 'I want to use this tool to add two 15 and 10.'
}, indent=2)}
```

[/INST]

[USER_QUESTION]
"{userQuestion}"
[/USER_QUESTION]

Assistant: ```json
{{
    "{TOOL_NAME}": """
    "{TOOL_INPUT}": """
    "{TOOL_PURPOSE}": """
'''


class NonExistentToolException(Exception):

    def __init__(self, nonValidName: str) -> None:
        super().__init__(f'There is no Tool named "{nonValidName}.')


def getToolsDescriptions(tools: dict[str, Tool]) -> str:
    totalDesc = ''
    for tool in tools.values():
        totalDesc += f'{tool.getDescriptionString()}\n'
    return totalDesc


def getToolByName(name: str, tools: dict[str, Tool]) -> Tool:
    if name not in tools.keys():
        raise NonExistentToolException(name)
    return tools[name]

class ToolSelection:
    def __init__(self, selectedTool: Tool, toolInput: any, toolPurpose: str) -> None:
        self._tool = selectedTool
        self._toolInput = toolInput
        self._toolPurpose = toolPurpose

    def getTool(self) -> Tool:
        return self._tool
    
    def getToolInput(self) -> any:
        return self._toolInput
    
    def getToolPurpose(self) -> str:
        return self._toolPurpose
    
    def toString(self) -> str:
        return f'''
- Selected Tool: {self.getTool().name}
- Tool purpose: {self.getToolPurpose()}
- Tool input: {self.getToolInput()}
'''


def queryAgent(userQuestion: str, memoryAsStr: str, tools: dict[str, Tool], printPrompt: bool = False) -> ToolSelection:
    prompt = _getAgentPrompt(userQuestion, memoryAsStr, getToolsDescriptions(tools))

    # if printPrompt:
    #     sys.stderr.write(prompt)

    llmClient = LLM_Client.getInstance()
    response = llmClient.queryJSON(prompt)

    if printPrompt:
        sys.stderr.write(f'\nGENERATED RESPONSE: \n{json.dumps(response, indent=2)}\n')

    tool = getToolByName(response[TOOL_NAME], tools)
    return ToolSelection(tool, response[TOOL_INPUT], response[TOOL_PURPOSE])

