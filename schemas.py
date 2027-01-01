from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Literal

OCstatus = Literal["Em análise", "Em andamento", "Concluído", "Cancelado"]
OCurgencia = Literal["Em análise", "Baixa", "Media", "Alta", "Critica"]
TabelaOcorrencia = Literal["ocorrenciasCliente", "ocorrenciasInterno"]

class EntradaBase_ocorrencia (BaseModel):
    problema : str = Field(min_length=3, max_length=50)

class EntradaCliente_ocorrencia (EntradaBase_ocorrencia):
    cliente : str = Field(min_length=3, max_length=50)
    prazo : str = Field(min_length=3, max_length=50)

class SaidaCliente_ocorrencia (EntradaCliente_ocorrencia):
    id: UUID
    data_hora : datetime
    status : OCstatus
    urgencia : OCurgencia

class EntradaInterno_ocorrencia (EntradaBase_ocorrencia):
    local : str = Field(min_length=3, max_length=50)
    solicitante : str = Field(min_length=3, max_length=50)

class SaidaInterno_ocorrencia (EntradaInterno_ocorrencia):
    id: UUID
    data_hora : datetime
    status : OCstatus
    urgencia : OCurgencia

class AtualizarOcorrencia(BaseModel):
    status : OCstatus | None = None
    urgencia : OCurgencia | None = None

