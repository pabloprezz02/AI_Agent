from google import genai
from google.genai import types
import json
import time


####### ! MODELOS DE GEMINI ######
# MODEL = 'gemini-2.5-flash'
'''Modelo específico de Gemini.'''
MODEL = 'gemini-3-flash-preview'


class LLM_Client:

    RETRY_DELAY = 20
    MAX_RETRIES = 1

    llm_client = None
    '''
    Atributos:

        - llm_client: el Client de genai que se usará para realizar las peticiones.
    '''

    @classmethod
    def getInstance(cls, api_key: str | None = None):
        if cls.llm_client is None:
            if api_key is None:
                raise Exception('Api Key is None.')
            cls.llm_client = LLM_Client(api_key)
        return cls.llm_client

    def __init__(self, api_key):
        '''
        Inicialización: se inicializa el llm_client usando la ApiKey global.
        '''
        
        try:
            self.llm_client = genai.Client(api_key=api_key)
        except Exception as e:
            print(e)
            raise e
        

    def query(self, prompt: str, config: types.GenerateContentConfig = None):
        '''
        Realiza una consulta al LLM.
        '''
        retries = 0
        while retries < LLM_Client.MAX_RETRIES:
            try:
                response = self.llm_client.models.generate_content(model=MODEL, contents=prompt, config=config).text
                return response
            except Exception as e:
                retries += 1
                if(retries >= LLM_Client.MAX_RETRIES):
                    raise e
                time.sleep(LLM_Client.RETRY_DELAY)

        
    def queryJSON(self, prompt: str):
        config = types.GenerateContentConfig(response_mime_type='application/json')
        return json.loads(self.query(f'''\
```txt\n
{prompt}
```''', config))