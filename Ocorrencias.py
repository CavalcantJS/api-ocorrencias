from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import datetime

app = FastAPI()
ocorrenciasCliente: dict[UUID, dict] = {}
ocorrenciasInterno: dict[UUID, dict] = {}


class EntradaBase_ocorrencia (BaseModel):
    problema : str = Field(min_length=3, max_length=50)

class EntradaInterno_ocorrencia (EntradaBase_ocorrencia):
    local : str = Field(min_length=3, max_length=50)
    solicitante : str = Field(min_length=3, max_length=50)

class EntradaCliente_ocorrencia (EntradaBase_ocorrencia):
    cliente : str = Field(min_length=3, max_length=50)
    prazo : str = Field(min_length=3, max_length=50)

class SaidaInterno_ocorrencia (EntradaInterno_ocorrencia):
    id: UUID
    data_hora : datetime
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"]
    urgencia : Literal["Em análise", "Baixa", "Media", "Alta", "Critica"]

class SaidaCliente_ocorrencia (EntradaCliente_ocorrencia):
    id: UUID
    data_hora : datetime
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"]
    urgencia : Literal["Em análise", "Baixa", "Media", "Alta", "Critica"]

class Atualizar_OcCliente(BaseModel):
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"] | None = None
    urgencia: Literal["Em análise", "Baixa", "Media", "Alta", "Critica"] | None = None

class Atualizar_OcInterno(BaseModel):
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"] | None = None
    urgencia: Literal["Em análise", "Baixa", "Media", "Alta", "Critica"] | None = None

@app.post("/ocorrenciasCliente", status_code=201, response_model=SaidaCliente_ocorrencia)
def criar_ocorrenciaCliente(dados: EntradaCliente_ocorrencia):
    novo_id = uuid4()
    OcorrenciaCliente_completa = {
        "id": novo_id,
        "data_hora" : datetime.now(),
        "cliente": dados.cliente,
        "problema": dados.problema,
        "status": "Em análise",
        "urgencia": "Em análise",
        "prazo": dados.prazo
        }
    ocorrenciasCliente[novo_id] = OcorrenciaCliente_completa
    return OcorrenciaCliente_completa

@app.get("/ocorrenciasCliente/", response_model=list[SaidaCliente_ocorrencia])
def listar_ocorrenciasCliente():
   
    return list(ocorrenciasCliente.values())

@app.post("/ocorrenciasInterno", status_code=201, response_model=SaidaInterno_ocorrencia)
def criar_ocorrenciaInterno(dados: EntradaInterno_ocorrencia):
    novo_id = uuid4()
    OcorrenciaInterno_completa = {
        "id": novo_id,
        "data_hora" : datetime.now(),
        "local": dados.local,
        "problema": dados.problema,
        "status": "Em análise", 
        "urgencia": "Em análise", 
        "solicitante": dados.solicitante
        }
    ocorrenciasInterno[novo_id] = OcorrenciaInterno_completa
    return OcorrenciaInterno_completa

@app.get("/ocorrenciasInterno/", response_model=list[SaidaInterno_ocorrencia])
def listar_ocorrenciasInterno():
   
    return list(ocorrenciasInterno.values())

@app.patch("/ocorrenciasCliente/{novo_id}", response_model = SaidaCliente_ocorrencia)
def atualizar_OcCliente(novo_id: UUID, dados: Atualizar_OcCliente):
    if novo_id not in ocorrenciasCliente:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")
    
    OcorrenciaCliente_completa =  ocorrenciasCliente[novo_id]

    if dados.status is not None:
        OcorrenciaCliente_completa["status"] = dados.status
    if dados.urgencia is not None:
        OcorrenciaCliente_completa["urgencia"] = dados.urgencia

    return OcorrenciaCliente_completa

@app.patch("/ocorrenciasInterno/{novo_id}", response_model = SaidaInterno_ocorrencia)
def atualizar_OcInterno(novo_id: UUID, dados: Atualizar_OcInterno):
    if novo_id not in ocorrenciasInterno:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")
    
    OcorrenciaInterno_completa =  ocorrenciasInterno[novo_id]

    if dados.status is not None:
        OcorrenciaInterno_completa["status"] = dados.status
    if dados.urgencia is not None:
        OcorrenciaInterno_completa["urgencia"] = dados.urgencia

    return OcorrenciaInterno_completa
    
