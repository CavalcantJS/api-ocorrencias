from fastapi import FastAPI
from rotas.rotas_cliente import router as router_cliente
from rotas.rotas_interno import router as router_interno
from crud.connect import inicializar_banco

inicializar_banco()

app = FastAPI(title="API de Ocorrências", version="1.0.0")
app.include_router(router_cliente)
app.include_router(router_interno)