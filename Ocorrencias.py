from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import datetime

app = FastAPI()
ocorrencias: dict[UUID, dict] = {}

class Entrada_ocorrencia (BaseModel):
    data_hora : str
    local : str = Field(min_length=3, max_length=50)
    problema : str = Field(min_length=3, max_length=50)
    recorrencia : Literal["diariamente", "semanalmente", "mensalmente", "anualmente", "primeira vez"]
    urgencia : Literal["baixa", "media", "alta", "critica"]

    @field_validator("data_hora")
    @classmethod
    def validar_data_hora(cls, valor: str) -> str:
        try:
            datetime.strptime(valor, "%d/%m/%Y %H:%M")
        except ValueError:
            raise ValueError("Formato de data e hora inválido. Use o formato DD/MM/AAAA HH:MM.")
        return valor

@app.post("/ocorrencias", status_code=201)
def criar_ocorrencia(dados: Entrada_ocorrencia):
    novo_id = uuid4()
    Ocorrencia_completa = {
        "id": novo_id,
        "data_hora" : dados.data_hora,
        "local": dados.local,
        "problema": dados.problema,
        "recorrencia": dados.recorrencia,
        "urgencia": dados.urgencia 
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