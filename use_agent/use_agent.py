import os, json
import pandas as pd
from nltk.corpus import movie_reviews as mr
from argparse import ArgumentParser

_FILEPATH = os.path.abspath(__file__)
_DIRPATH = os.path.dirname(_FILEPATH)
AGENT_PATH = os.path.join(_DIRPATH, '.') 
MODULES_PATH = os.path.join(AGENT_PATH, 'V5NvidiaAgent')


import V5NvidiaAgent.agentCoreV5 as ac
import V5NvidiaAgent.agentTools as agentTools
import V5NvidiaAgent.modules.serialization.default_serializer as default_serializer
from truncated_object.truncated_factory import TruncatedDictionary
from tools.index import DualFauxTool
from V5NvidiaAgent.modules.queryLLM.llm import LLM_Client


TOOLS = agentTools.TOOLS_SIN_ANIDAR

FAUX_TOOL = DualFauxTool

API_KEY = 'api_key'


def parse_arguments() -> dict:
    parser = ArgumentParser()
    parser.add_argument('--apikey', required=True, help='Gemini API Key that will be used by the agent.')
    args = parser.parse_args()
    return {
        API_KEY: args.apikey
    }


def get_data() -> pd.DataFrame:
    NUM_REVS = 100
    reviews = [[mr.open(fid).read(), cat] for cat in mr.categories() for fid in mr.fileids(cat)][:NUM_REVS]
    return pd.DataFrame({
        'review': [rev for rev, _ in reviews],
        'category': [cat for _, cat in reviews]
    })


def main():
    data = get_data()
    quit = False
    memory = None

    args = parse_arguments()
    LLM_Client.getInstance(args[API_KEY])

    while not quit:
        question = input(f'Insert a question here (write q to exit):\n')
        if question == 'q': 
            quit = True
        else:
            response, memorySummary = ac.execCore(question, TOOLS, FAUX_TOOL(), previousExecutions=memory, initialData=data, printResults=True, returnMemory=True)
            memory = memorySummary
            print(f'####### MEMORY #######\n{json.dumps(memory, default=default_serializer.default_serialize, indent=2, ensure_ascii=True)}')
            print(f'\n\n{TruncatedDictionary(response)}')

if __name__ == "__main__":
    main()