from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
from Connect import conectar, inicializar_banco

app = FastAPI(title="API de Ocorrências", version="1.0.0")
inicializar_banco()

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

def Buscar_ocorrencia(Tabela_Ocorrencia: TabelaOcorrencia, novo_id: UUID):
    conn = conectar()
    linha = conn.execute(f"SELECT * FROM {Tabela_Ocorrencia} WHERE id = ?", (str(novo_id),),).fetchone()
    conn.close()

    if linha is None:
        raise HTTPException(status_code=404, detail="Ocorrência não encontrada")
    return dict(linha)


def Atualizar_ocorrencia(TabelaOcorrencia: TabelaOcorrencia, novo_id: UUID, dados: AtualizarOcorrencia): 
    Buscar_ocorrencia(TabelaOcorrencia, novo_id)
    conn = conectar()

    if dados.status is not None:
        conn.execute(f"UPDATE {TabelaOcorrencia} SET status = ? WHERE id = ?", (dados.status, str(novo_id)))
    if dados.urgencia is not None:
        conn.execute(f"UPDATE {TabelaOcorrencia} SET urgencia = ? WHERE id = ?", (dados.urgencia, str(novo_id)))

    conn.commit()
    conn.close()
    return Buscar_ocorrencia(TabelaOcorrencia, novo_id)

def Deletar_ocorrencia(TabelaOcorrencia: TabelaOcorrencia, novo_id: UUID):
    Ocorrencia_completa =  Buscar_ocorrencia(TabelaOcorrencia, novo_id)
    
    if Ocorrencia_completa["status"] != "Em análise":
        raise HTTPException(status_code=409, detail="Apenas ocorrencias em análise podem ser deletadas")

    conn = conectar()
    conn.execute(f"DELETE FROM {TabelaOcorrencia} WHERE id = ?", (str(novo_id),))
    conn.commit()
    conn.close()
    return Ocorrencia_completa

@app.post("/ocorrenciasCliente", status_code=201, response_model=SaidaCliente_ocorrencia)
def criar_ocorrenciaCliente(dados: EntradaCliente_ocorrencia):
    novo_id = uuid4()
    data_hora = datetime.now()
    DataString = data_hora.isoformat()
    conn = conectar()

    conn.execute(
        "INSERT INTO ocorrenciasCliente (id, data_hora, cliente, problema, status, urgencia, prazo) VALUES (?,?,?,?,?,?,?)",
        (str(novo_id), DataString, dados.cliente, dados.problema, "Em análise", "Em análise", dados.prazo)
    )
    conn.commit()
    conn.close()

    return { "id": novo_id, "data_hora": data_hora, "cliente": dados.cliente, "problema": dados.problema, "status": "Em análise", "urgencia": "Em análise", "prazo": dados.prazo } 

@app.get("/ocorrenciasCliente/", response_model=list[SaidaCliente_ocorrencia])
def listar_ocorrenciasCliente(
    data_hora : str | None = None,
    cliente : str | None = None,
    problema : str | None = None,
    prazo : str | None = None,
    status : OCstatus | None = None,
    urgencia : OCurgencia | None = None,
    ):

    query = "SELECT * FROM ocorrenciasCliente"
    condicoes = []
    parametros = []

    if data_hora is not None:
        condicoes.append("strftime('%d/%m/%Y', data_hora) LIKE ?")
        parametros.append(f"%{data_hora}%")

    if cliente is not None:
        condicoes.append("LOWER(cliente) LIKE ?")
        parametros.append(f"%{cliente.lower()}%")

    if problema is not None:
        condicoes.append("LOWER(problema) LIKE ?")
        parametros.append(f"%{problema.lower()}%")

    if prazo is not None:
        condicoes.append("LOWER(prazo) LIKE ?")
        parametros.append(f"%{prazo.lower()}%")

    if status is not None:
        condicoes.append("status = ?")
        parametros.append(status)

    if urgencia is not None:
        condicoes.append("urgencia = ?")
        parametros.append(urgencia)

    if condicoes:
        query += " WHERE " + " AND ".join(condicoes)

    conn = conectar()
    linhas = conn.execute(query, parametros).fetchall()
    conn.close()

    return [dict(linha) for linha in linhas]

@app.get("/ocorrenciasCliente/{novo_id}", response_model=SaidaCliente_ocorrencia)
def obter_ocorrenciaCliente(novo_id: UUID):
    return Buscar_ocorrencia("ocorrenciasCliente", novo_id)

@app.patch("/ocorrenciasCliente/{novo_id}", response_model = SaidaCliente_ocorrencia)
def atualizar_OcCliente(novo_id: UUID, dados: AtualizarOcorrencia):
   return Atualizar_ocorrencia("ocorrenciasCliente", novo_id, dados)

@app.delete("/ocorrenciasCliente/{novo_id}", status_code=200, response_model=SaidaCliente_ocorrencia)
def deletar_ocorrenciaCliente(novo_id: UUID):
    return Deletar_ocorrencia("ocorrenciasCliente", novo_id)

@app.post("/ocorrenciasInterno", status_code=201, response_model=SaidaInterno_ocorrencia)
def criar_ocorrenciaInterno(dados: EntradaInterno_ocorrencia):
    novo_id = uuid4()
    data_hora = datetime.now()
    DataString = data_hora.isoformat()
    conn = conectar()

    conn.execute(
        "INSERT INTO ocorrenciasInterno (id, data_hora, local, problema, solicitante, status, urgencia) VALUES (?,?,?,?,?,?,?)",
    (str(novo_id), DataString, dados.local, dados.problema, dados.solicitante, "Em análise", "Em análise"))

    conn.commit()
    conn.close()

    return { "id": novo_id, "data_hora": data_hora, "local": dados.local, "problema": dados.problema, "solicitante": dados.solicitante, "status": "Em análise", "urgencia": "Em análise" }

@app.get("/ocorrenciasInterno/", response_model=list[SaidaInterno_ocorrencia])
def listar_ocorrenciasInterno(
    data_hora : str | None = None,
    local : str | None = None,
    problema : str | None = None,
    solicitante : str | None = None,
    status : OCstatus | None = None,
    urgencia : OCurgencia | None = None
    ):

    query = "SELECT * FROM ocorrenciasInterno"
    condicoes = []
    parametros = []

    if data_hora is not None:
        condicoes.append("strftime('%d/%m/%Y', data_hora) LIKE ?")
        parametros.append(f"%{data_hora}%")
    if local is not None:
        condicoes.append("LOWER(local) LIKE ?")
        parametros.append(f"%{local.lower()}%")
    if problema is not None:
        condicoes.append("LOWER(problema) LIKE ?")
        parametros.append(f"%{problema.lower()}%")
    if solicitante is not None:
        condicoes.append("LOWER(solicitante) LIKE ?")
        parametros.append(f"%{solicitante.lower()}%")
    if status is not None:
        condicoes.append("status = ?")
        parametros.append(status)
    if urgencia is not None:
        condicoes.append("urgencia = ?")
        parametros.append(urgencia)

    if condicoes:
        query += " WHERE " + " AND ".join(condicoes)

    conn = conectar()
    linhas = conn.execute(query, parametros).fetchall()
    conn.close()
    
    return [dict(linha) for linha in linhas]

@app.get("/ocorrenciasInterno/{novo_id}", response_model=SaidaInterno_ocorrencia)
def obter_ocorrenciaInterno(novo_id: UUID):
    return Buscar_ocorrencia("ocorrenciasInterno", novo_id)

@app.patch("/ocorrenciasInterno/{novo_id}", response_model = SaidaInterno_ocorrencia)
def atualizar_OcInterno(novo_id: UUID, dados: AtualizarOcorrencia):
    return Atualizar_ocorrencia("ocorrenciasInterno", novo_id, dados)
    

@app.delete("/ocorrenciasInterno/{novo_id}", status_code=200, response_model=SaidaInterno_ocorrencia)
def deletar_ocorrenciaInterno(novo_id: UUID):
    return Deletar_ocorrencia("ocorrenciasInterno", novo_id)