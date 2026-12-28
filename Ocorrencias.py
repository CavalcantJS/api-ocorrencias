from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import date, datetime

app = FastAPI()
ocorrenciasCliente: dict[UUID, dict] = {}
ocorrenciasInterno: dict[UUID, dict] = {}


class EntradaBase_ocorrencia (BaseModel):
    problema : str = Field(min_length=3, max_length=50)

class EntradaCliente_ocorrencia (EntradaBase_ocorrencia):
    cliente : str = Field(min_length=3, max_length=50)
    prazo : str = Field(min_length=3, max_length=50)

class SaidaCliente_ocorrencia (EntradaCliente_ocorrencia):
    id: UUID
    data_hora : datetime
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"]
    urgencia : Literal["Em análise", "Baixa", "Media", "Alta", "Critica"]

class Atualizar_OcCliente(BaseModel):
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"] | None = None
    urgencia: Literal["Em análise", "Baixa", "Media", "Alta", "Critica"] | None = None

class EntradaInterno_ocorrencia (EntradaBase_ocorrencia):
    local : str = Field(min_length=3, max_length=50)
    solicitante : str = Field(min_length=3, max_length=50)

class SaidaInterno_ocorrencia (EntradaInterno_ocorrencia):
    id: UUID
    data_hora : datetime
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"]
    urgencia : Literal["Em análise", "Baixa", "Media", "Alta", "Critica"]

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
def listar_ocorrenciasCliente(
    data_hora : date | None = None,
    cliente : str | None = None,
    problema : str | None = None,
    prazo : str | None = None,
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"] | None = None,
    urgencia: Literal["Em análise", "Baixa", "Media", "Alta", "Critica"] | None = None,
    ):

    resultado = list(ocorrenciasCliente.values())

    if data_hora is not None:
        resultado = [t for t in resultado if t["data_hora"].date() == data_hora]

    if cliente is not None:
        resultado = [t for t in resultado if cliente.lower() in t["cliente"].lower()]

    if problema is not None:
        resultado = [t for t in resultado if problema.lower() in t["problema"].lower()]

    if prazo is not None:
        resultado = [t for t in resultado if prazo.lower() in t["prazo"].lower()]

    if status is not None:
        resultado = [t for t in resultado if t["status"] == status]

    if urgencia is not None:
        resultado = [t for t in resultado if t["urgencia"] == urgencia]

    return resultado

@app.get("/ocorrenciasCliente/{novo_id}", response_model=SaidaCliente_ocorrencia)
def obter_ocorrenciaCliente(novo_id: UUID):
    if novo_id not in ocorrenciasCliente:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")
    return ocorrenciasCliente[novo_id]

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

@app.delete("/ocorrenciasCliente/{novo_id}", status_code=200, response_model=SaidaCliente_ocorrencia)
def deletar_ocorrenciaCliente(novo_id: UUID):
    if novo_id not in ocorrenciasCliente:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")

    OcorrenciaCliente_completa = ocorrenciasCliente[novo_id]
    if OcorrenciaCliente_completa["status"] != "Em análise":
        raise HTTPException(status_code=409, detail= "Apenas ocorrencias em análise podem ser deletadas")

    ocorrencia_removida = ocorrenciasCliente.pop(novo_id)
    return ocorrencia_removida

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
def listar_ocorrenciasInterno(
    data_hora : date | None = None,
    local : str | None = None,
    problema : str | None = None,
    solicitante : str | None = None,
    status: Literal["Em análise", "Em andamento", "Concluído", "Cancelado"] | None = None,
    urgencia: Literal["Em análise", "Baixa", "Media", "Alta", "Critica"] | None = None
    ):
    resultado = list(ocorrenciasInterno.values())

    if data_hora is not None:
        resultado = [t for t in resultado if t["data_hora"].date() == data_hora]
    if local is not None:
        resultado = [t for t in resultado if local.lower() in t["local"].lower()]
    if problema is not None:
        resultado = [t for t in resultado if problema.lower() in t["problema"].lower()] 
    if solicitante is not None:
        resultado = [t for t in resultado if solicitante.lower() in t["solicitante"].lower()]
    if status is not None:
        resultado = [t for t in resultado if t["status"] == status]
    if urgencia is not None:
        resultado = [t for t in resultado if t["urgencia"] == urgencia]

    return resultado

@app.get("/ocorrenciasInterno/{novo_id}", response_model=SaidaInterno_ocorrencia)
def obter_ocorrenciaInterno(novo_id: UUID):
    if novo_id not in ocorrenciasInterno:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")
    return ocorrenciasInterno[novo_id]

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
    

@app.delete("/ocorrenciasInterno/{novo_id}", status_code=200, response_model=SaidaInterno_ocorrencia)
def deletar_ocorrenciaInterno(novo_id: UUID):
    if novo_id not in ocorrenciasInterno:
        raise HTTPException(status_code=404, detail="Ocorrencia não encontrada")

    OcorrenciaInterno_completa = ocorrenciasInterno[novo_id]
    if OcorrenciaInterno_completa["status"] != "Em análise":
        raise HTTPException(status_code=409, detail= "Apenas ocorrencias em análise podem ser deletadas")

    ocorrencia_removida = ocorrenciasInterno.pop(novo_id)
    return ocorrencia_removida