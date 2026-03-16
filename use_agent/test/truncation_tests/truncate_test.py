import sys, os
import pandas as pd

_FILEPATH = os.path.abspath(__file__)
_DIRPATH = os.path.dirname(_FILEPATH)
DATA_PATH = os.path.join(_DIRPATH, 'datosPrueba.json')

from use_agent.truncated_object.truncated_factory import TruncatedFactory


proyecto_software = {
    "nombre": "Sistema de Factoría Inteligente",
    "version": 1.5,
    "activo": True,
    "equipo": [
        {
            "nombre": "Ana",
            "rol": "Lead Developer",
            "lenguajes": ["Python", "C++", "Rust"]
        },
        {
            "nombre": "Carlos",
            "rol": "QA Engineer",
            "lenguajes": ["Python", "JavaScript"]
        }
    ],
    "infraestructura": {
        "servidores": ["AWS-East-1", "Azure-West-2"],
        "base_de_datos": {
            "tipo": "PostgreSQL",
            "nodos": 3,
            "backups_activos": True
        }
    },
    "hitos_completados": [2024, 2025]
}


def main():
    data = pd.read_json(DATA_PATH).to_dict(orient='records')
    print(TruncatedFactory.getTruncated(data))

    print()
    truncated = TruncatedFactory.getTruncated(proyecto_software)
    print(truncated)
    print(type(truncated).__name__)

if __name__ == "__main__":
    main()
