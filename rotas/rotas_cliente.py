from fastapi import APIRouter
from uuid import UUID, uuid4
from schemas import OCstatus, OCurgencia, EntradaCliente_ocorrencia, SaidaCliente_ocorrencia, AtualizarOcorrencia
from crud.connect import conectar
from crud.auxiliar import Atualizar_ocorrencia, Deletar_ocorrencia, Buscar_ocorrencia
from datetime import datetime

router = APIRouter(prefix="/cliente", tags=["Ocorrências Cliente"])

@router.post("/", status_code=201, response_model=SaidaCliente_ocorrencia)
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

@router.get("/", response_model=list[SaidaCliente_ocorrencia])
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

@router.get("/{novo_id}", response_model=SaidaCliente_ocorrencia)
def obter_ocorrenciaCliente(novo_id: UUID):
    return Buscar_ocorrencia("ocorrenciasCliente", novo_id)

@router.patch("/{novo_id}", response_model = SaidaCliente_ocorrencia)
def atualizar_OcCliente(novo_id: UUID, dados: AtualizarOcorrencia):
   return Atualizar_ocorrencia("ocorrenciasCliente", novo_id, dados)

@router.delete("/{novo_id}", status_code=200, response_model=SaidaCliente_ocorrencia)
def deletar_ocorrenciaCliente(novo_id: UUID):
    return Deletar_ocorrencia("ocorrenciasCliente", novo_id)