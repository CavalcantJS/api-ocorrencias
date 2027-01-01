from fastapi import APIRouter
from uuid import UUID, uuid4
from schemas import OCstatus, OCurgencia, EntradaInterno_ocorrencia, SaidaInterno_ocorrencia, AtualizarOcorrencia
from crud.connect import conectar
from crud.auxiliar import Atualizar_ocorrencia, Deletar_ocorrencia, Buscar_ocorrencia
from datetime import datetime

router = APIRouter(prefix= "/interno", tags=["Ocorrências Interno"])

@router.post("/", status_code=201, response_model=SaidaInterno_ocorrencia)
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

@router.get("/", response_model=list[SaidaInterno_ocorrencia])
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

@router.get("/{novo_id}", response_model=SaidaInterno_ocorrencia)
def obter_ocorrenciaInterno(novo_id: UUID):
    return Buscar_ocorrencia("ocorrenciasInterno", novo_id)

@router.patch("/{novo_id}", response_model = SaidaInterno_ocorrencia)
def atualizar_OcInterno(novo_id: UUID, dados: AtualizarOcorrencia):
    return Atualizar_ocorrencia("ocorrenciasInterno", novo_id, dados)
    

@router.delete("/{novo_id}", status_code=200, response_model=SaidaInterno_ocorrencia)
def deletar_ocorrenciaInterno(novo_id: UUID):
    return Deletar_ocorrencia("ocorrenciasInterno", novo_id)