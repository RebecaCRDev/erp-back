from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, usuarios, clientes, proveedores, productos_proveedor, productos, almacenes, inventario, transformaciones, pedidos_proveedor, pedidos_cliente, envios, pagos, dashboard, facturas_compra, facturas_venta, escandallos, fabricaciones, config_costes

app = FastAPI(title="CrudoEstudio ERP", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(clientes.router)
app.include_router(proveedores.router)
app.include_router(productos_proveedor.router)
app.include_router(productos.router)
app.include_router(almacenes.router)
app.include_router(inventario.router)
app.include_router(transformaciones.router)
app.include_router(pedidos_proveedor.router)
app.include_router(pedidos_cliente.router)
app.include_router(envios.router)
app.include_router(pagos.router)
app.include_router(dashboard.router)
app.include_router(facturas_compra.router)
app.include_router(facturas_venta.router)
app.include_router(escandallos.router)
app.include_router(fabricaciones.router)
app.include_router(config_costes.router)


@app.get("/")
def root():
    return {"message": "CrudoEstudio ERP API v1.0", "status": "running"}
