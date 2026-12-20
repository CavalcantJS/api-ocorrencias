from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
ocorrencias: dict[UUID, dict] = {}

class Entrada_ocorrencia (BaseModel):
    data_hora : str
    local : str
    problema : str
    recorrencia : str
    nivel : str

@app.post("/ocorrencias", status_code=201)
def criar_ocorrencia(dados: Entrada_ocorrencia):
    novo_id = uuid4()
    Ocorrencia_completa = {
        "id": novo_id,
        "data_hora" : dados.data_hora,
        "local": dados.local,
        "problema": dados.problema,
        "recorrencia": dados.recorrencia,
        "nivel": dados.nivel 
        }
    ocorrencias[novo_id] = Ocorrencia_completa
    return Ocorrencia_completa

@app.get("/ocorrencias/{ocorrencia_id}")
def buscar_ocorrencia(ocorrencia_id: UUID):
    if ocorrencia_id not in ocorrencias:
        raise HTTPException(
            status_code=404,
            detail="o ID digitado nao corresponde a nenhuma ocorrencia salva no sistema."
        )
    return ocorrencias[ocorrencia_id]