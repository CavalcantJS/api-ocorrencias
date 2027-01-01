
from fastapi import HTTPException
from uuid import UUID
from crud.connect import conectar
from schemas import AtualizarOcorrencia, TabelaOcorrencia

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
