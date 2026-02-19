from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.cliente import Cliente
from app.models.proveedor import Proveedor
from app.models.producto import Producto, ProductoProveedor
from app.models.pedido import PedidoCliente, PedidoProveedor
from app.models.pago_envio import Pago, Envio
from app.models.almacen import InventarioProducto, InventarioProveedor
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_stats(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    total_clientes = db.query(func.count(Cliente.id_cliente)).filter(Cliente.estado == "activo").scalar() or 0
    total_proveedores = db.query(func.count(Proveedor.id_proveedor)).filter(Proveedor.estado == "activo").scalar() or 0
    total_productos = db.query(func.count(Producto.id_producto)).filter(Producto.estado == "activo").scalar() or 0
    total_productos_prov = db.query(func.count(ProductoProveedor.id_producto_proveedor)).filter(ProductoProveedor.estado == "activo").scalar() or 0

    pedidos_cli_total = db.query(func.count(PedidoCliente.id_pedido_cliente)).scalar() or 0
    pedidos_cli_pendientes = db.query(func.count(PedidoCliente.id_pedido_cliente)).filter(PedidoCliente.estado == "pendiente").scalar() or 0
    ventas_total = db.query(func.coalesce(func.sum(PedidoCliente.total), 0)).scalar() or 0

    pedidos_prov_total = db.query(func.count(PedidoProveedor.id_pedido_proveedor)).scalar() or 0
    pedidos_prov_pendientes = db.query(func.count(PedidoProveedor.id_pedido_proveedor)).filter(PedidoProveedor.estado == "pendiente").scalar() or 0
    compras_total = db.query(func.coalesce(func.sum(PedidoProveedor.total), 0)).scalar() or 0

    pagos_completados = db.query(func.coalesce(func.sum(Pago.monto_pago), 0)).filter(Pago.estado_pago == "completado").scalar() or 0
    pagos_pendientes = db.query(func.coalesce(func.sum(Pago.monto_pago), 0)).filter(Pago.estado_pago == "pendiente").scalar() or 0

    envios_pendientes = db.query(func.count(Envio.id_envio)).filter(Envio.estado_envio.in_(["preparando", "en_transito"])).scalar() or 0

    stock_produccion = db.query(func.coalesce(func.sum(InventarioProducto.stock_actual), 0)).scalar() or 0
    stock_recepcion = db.query(func.coalesce(func.sum(InventarioProveedor.stock_actual), 0)).scalar() or 0

    stock_bajo_prod = db.query(func.count()).filter(InventarioProducto.stock_actual <= InventarioProducto.stock_minimo, InventarioProducto.stock_actual > 0).scalar() or 0
    stock_bajo_prov = db.query(func.count()).filter(InventarioProveedor.stock_actual <= InventarioProveedor.stock_minimo, InventarioProveedor.stock_actual > 0).scalar() or 0

    ultimos_pedidos_cli = db.query(PedidoCliente).order_by(PedidoCliente.id_pedido_cliente.desc()).limit(5).all()
    ultimos_pedidos_prov = db.query(PedidoProveedor).order_by(PedidoProveedor.id_pedido_proveedor.desc()).limit(5).all()

    return {
        "resumen": {
            "clientes": total_clientes,
            "proveedores": total_proveedores,
            "productos": total_productos,
            "productos_proveedor": total_productos_prov,
        },
        "ventas": {
            "total_pedidos": pedidos_cli_total,
            "pendientes": pedidos_cli_pendientes,
            "ingresos": float(ventas_total),
        },
        "compras": {
            "total_pedidos": pedidos_prov_total,
            "pendientes": pedidos_prov_pendientes,
            "gastos": float(compras_total),
        },
        "pagos": {
            "cobrados": float(pagos_completados),
            "pendientes": float(pagos_pendientes),
        },
        "envios_pendientes": envios_pendientes,
        "stock": {
            "produccion": stock_produccion,
            "recepcion": stock_recepcion,
            "alertas_bajo": stock_bajo_prod + stock_bajo_prov,
        },
        "ultimos_pedidos_cliente": [
            {"id": p.id_pedido_cliente, "cliente": p.cliente.nombre if p.cliente else "-", "total": float(p.total), "estado": p.estado, "fecha": str(p.fecha)}
            for p in ultimos_pedidos_cli
        ],
        "ultimos_pedidos_proveedor": [
            {"id": p.id_pedido_proveedor, "proveedor": p.proveedor.nombre if p.proveedor else "-", "total": float(p.total), "estado": p.estado, "fecha": str(p.fecha)}
            for p in ultimos_pedidos_prov
        ],
    }
