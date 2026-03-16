import json
import pandas as pd


def _serializeOthers(object):
    return str(object)


def _serializeJSON(object):
    try:
        return json.dumps(object, indent=2)
    except:
        return _serializeOthers(object)


def _serializeDF(object, partial: bool = True):    
    try:
        if not partial:
            return pd.DataFrame(object).to_dict(orient='records')
        return f'''
{pd.DataFrame(object)}
'''
    except:
        return _serializeJSON(object)


def default_serialize(object, partial: bool = True):
    return _serializeDF(object, partial)


def tabulate(string: str, n: int = 1):
    return ('\n' + ('\t' * n)).join(f'\n{string}'.split('\n'))


def serializeJSON(object, partial: bool = True):
    return json.dumps(object, indent=2, default=lambda object: default_serialize(object, partial=partial))


def main():
    object = {
        'dataframe': pd.DataFrame({'a': range(100), 'b': range(100, 200)}),
        'other': {
            'a': [i for i in range(100)],
            'b': 'Hola holita',
            'c': {
                'lista': ['a'] * 3,
                'dataframe': pd.DataFrame({'lower': [chr(i) for i in range(ord('a'), ord('z') + 1)], 'upper': [chr(i) for i in range(ord('A'), ord('Z') + 1)]})
            }
        }
    }  
    print(serializeJSON(object).replace('\\n', '\n'))


if __name__ == '__main__':
    main()