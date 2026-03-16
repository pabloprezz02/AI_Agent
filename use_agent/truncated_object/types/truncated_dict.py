from truncated_object.truncated_object import TruncatedObject


class TruncatedDictionary(TruncatedObject):

    def __init__(self, dictionary: dict):
        self._setValue(dictionary)
        self._setStrRep()

    
    def _setValue(self, dictionary: dict) -> None:
        if not isinstance(dictionary, dict):
            raise Exception(f'{dictionary} is not a dictionary.')
        self._value = dictionary

    
    def _setStrRep(self) -> None:
        indent = '\t'
        separator = (", \n" + f"{indent}")

        dictionary = self.getValue()
        asStr = separator.join([f'{key}: {str(dictionary[key])}'.replace('\n', f'\n{indent}') for key in dictionary.keys()])

        self._strRep = f'''{{
{indent}{asStr}        
}}\
'''