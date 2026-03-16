import pandas as pd

from truncated_object.truncated_factory import TruncatedFactory


def main():
    objects = [
        pd.DataFrame({'a': list(range(100)), 'b': list(range(200, 300))}),
        {'a': list(range(100)), 'b': list(range(200, 300))},
        {'a': list(range(10)), 'b': list(range(20, 30))},
        {'a': list(range(200)), 'b': [4, 5, 6]},
        'Hello, World!',
        90.2,
        list(range(500))
    ]

    TF = TruncatedFactory

    for i in range(len(objects)):
        obj = objects[i]
        truncated = TF.getTruncated(obj)

        print(f'################# {i} #################')
        print(type(truncated).__name__)
        print(truncated)


if __name__ == '__main__':
    main()