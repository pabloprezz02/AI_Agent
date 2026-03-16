import json

import tools.basic_tools.adder.adder_data as tool_data
from V5NvidiaAgent.modules.tools.tool import KeysBasedInputTool


class Adder(KeysBasedInputTool):

    KEYS = [NUMBER1, NUMBER2] = [tool_data.NUMBER1, tool_data.NUMBER2]

    name = tool_data.NAME
    description = tool_data.DESCRIPTION
    inputFormat = tool_data.INPUT_FORMAT


    @classmethod
    def is_valid_arg(cls, number: int) -> bool:
        if isinstance(number, int) and number > 0:
            return True
        raise Exception(f'{number} is not a natural number.')


    @classmethod
    def add(cls, number1: int, number2: int) -> int:
        if cls.is_valid_arg(number1) and cls.is_valid_arg(number2):
            return number1 + number2
        

    def exec(self, input):
        cls = Adder
        input = cls._parseInput(input)
        return cls.add(input[cls.NUMBER1], input[cls.NUMBER2])
    