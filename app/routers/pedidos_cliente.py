from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pedido import PedidoCliente, DetallePedidoCliente
from app.models.almacen import InventarioProducto, Almacen
from app.models.pago_envio import Pago
from app.schemas.pedido import PedidoCliCreate, PedidoCliResponse, DetallePedCliResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario
from sqlalchemy import func

router = APIRouter(prefix="/api/pedidos-cliente", tags=["Pedidos Cliente"])


def serialize_pedido(p):
    detalles = []
    for d in p.detalles:
        detalles.append(DetallePedCliResponse(
            id_producto=d.id_producto, cantidad=d.cantidad,
            precio_unitario=float(d.precio_unitario), impuestos=float(d.impuestos), subtotal=float(d.subtotal),
            producto_nombre=d.producto.nombre if d.producto else None
        ))
    return PedidoCliResponse(
        id_pedido_cliente=p.id_pedido_cliente, id_cliente=p.id_cliente,
        fecha=str(p.fecha), estado=p.estado, total=float(p.total),
        cliente_nombre=p.cliente.nombre if p.cliente else None, detalles=detalles
    )


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(PedidoCliente)
    total = query.count()
    items = query.order_by(PedidoCliente.id_pedido_cliente.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize_pedido(p) for p in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}", response_model=PedidoCliResponse)
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(PedidoCliente).filter(PedidoCliente.id_pedido_cliente == id).first()
    if not p:
        raise HTTPException(status_code=404, detail="No encontrado")
    return serialize_pedido(p)


@router.get("/{id}/factura")
def factura(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(PedidoCliente).filter(PedidoCliente.id_pedido_cliente == id).first()
    if not p:
        raise HTTPException(status_code=404, detail="No encontrado")

    total_pagado = db.query(func.coalesce(func.sum(Pago.monto_pago), 0)).filter(
        Pago.id_pedido_cliente == id, Pago.estado_pago == "completado"
    ).scalar()

    detalles = []
    subtotal_sin_iva = 0
    total_iva = 0
    for d in p.detalles:
        linea_base = float(d.precio_unitario) * d.cantidad
        linea_iva = float(d.impuestos)
        subtotal_sin_iva += linea_base
        total_iva += linea_iva
        detalles.append({
            "producto": d.producto.nombre if d.producto else "-",
            "cantidad": d.cantidad,
            "precio_unitario": float(d.precio_unitario),
            "base": linea_base,
            "iva": linea_iva,
            "total_linea": linea_base + linea_iva,
        })

    cliente_dir = None
    if p.cliente and p.cliente.id_direccion:
        from app.models.cliente import Direccion
        dir_obj = db.query(Direccion).filter(Direccion.id_direccion == p.cliente.id_direccion).first()
        if dir_obj:
            cliente_dir = {
                "calle": dir_obj.calle,
                "numero": dir_obj.numero,
                "codigo_postal": dir_obj.codigo_postal,
                "ciudad": dir_obj.ciudad,
            }

    return {
        "numero_factura": f"FAC-{p.id_pedido_cliente:04d}",
        "fecha": str(p.fecha),
        "estado_pedido": p.estado,
        "cliente": {
            "nombre": p.cliente.nombre if p.cliente else "-",
            "email": p.cliente.email if p.cliente else None,
            "telefono": p.cliente.telefono if p.cliente else None,
            "direccion": cliente_dir,
        },
        "empresa": {
            "nombre": "CrudoEstudio S.L.",
            "cif": "B12345678",
            "direccion": "Calle Ejemplo 1, 28001 Madrid",
            "email": "admin@crudoestudio.com",
            "telefono": "+34 600 000 000",
        },
        "detalles": detalles,
        "subtotal": subtotal_sin_iva,
        "total_iva": total_iva,
        "total": float(p.total),
        "total_pagado": float(total_pagado),
        "pendiente_cobro": float(p.total) - float(total_pagado),
    }


@router.post("/", response_model=PedidoCliResponse, status_code=201)
def crear(data: PedidoCliCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    for d in data.detalles:
        stock_total = db.query(func.coalesce(func.sum(InventarioProducto.stock_actual), 0)).filter(
            InventarioProducto.id_producto == d.id_producto
        ).scalar()
        if stock_total < d.cantidad:
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para producto {d.id_producto}. Disponible: {stock_total}")

    total = 0
    pedido = PedidoCliente(id_cliente=data.id_cliente, fecha=data.fecha, estado="pendiente")
    db.add(pedido)
    db.flush()
    for d in data.detalles:
        subtotal = d.cantidad * d.precio_unitario + d.impuestos
        total += subtotal
        detalle = DetallePedidoCliente(
            id_pedido_cliente=pedido.id_pedido_cliente,
            id_producto=d.id_producto, cantidad=d.cantidad,
            precio_unitario=d.precio_unitario, impuestos=d.impuestos, subtotal=subtotal
        )
        db.add(detalle)
        # Descontar stock del primer almacen que tenga disponible
        cantidad_pendiente = d.cantidad
        inventarios = db.query(InventarioProducto).filter(
            InventarioProducto.id_producto == d.id_producto,
            InventarioProducto.stock_actual > 0
        ).all()
        for inv in inventarios:
            if cantidad_pendiente <= 0:
                break
            descontar = min(inv.stock_actual, cantidad_pendiente)
            inv.stock_actual -= descontar
            cantidad_pendiente -= descontar

    pedido.total = total
    db.commit()
    db.refresh(pedido)
    return serialize_pedido(pedido)


@router.put("/{id}/estado")
def cambiar_estado(id: int, data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    pedido = db.query(PedidoCliente).filter(PedidoCliente.id_pedido_cliente == id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="No encontrado")
    pedido.estado = data.get("estado", pedido.estado)
    db.commit()
    return {"detail": "Estado actualizado"}


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    pedido = db.query(PedidoCliente).filter(PedidoCliente.id_pedido_cliente == id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(pedido)
    db.commit()
    return {"detail": "Eliminado"}
