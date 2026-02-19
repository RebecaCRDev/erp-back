from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pedido import PedidoProveedor, DetallePedidoProveedor
from app.models.almacen import InventarioProveedor, Almacen
from app.schemas.pedido import PedidoProvCreate, PedidoProvResponse, DetallePedProvResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/pedidos-proveedor", tags=["Pedidos Proveedor"])


def serialize_pedido(p):
    detalles = []
    for d in p.detalles:
        detalles.append(DetallePedProvResponse(
            id_producto_proveedor=d.id_producto_proveedor, cantidad=d.cantidad,
            precio_unitario=float(d.precio_unitario), subtotal=float(d.subtotal),
            producto_nombre=d.producto_proveedor.nombre if d.producto_proveedor else None
        ))
    return PedidoProvResponse(
        id_pedido_proveedor=p.id_pedido_proveedor, id_proveedor=p.id_proveedor,
        fecha=str(p.fecha), tiempo_entrega=p.tiempo_entrega, estado=p.estado,
        total=float(p.total), proveedor_nombre=p.proveedor.nombre if p.proveedor else None,
        detalles=detalles
    )


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(PedidoProveedor)
    total = query.count()
    items = query.order_by(PedidoProveedor.id_pedido_proveedor.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize_pedido(p) for p in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}", response_model=PedidoProvResponse)
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(PedidoProveedor).filter(PedidoProveedor.id_pedido_proveedor == id).first()
    if not p:
        raise HTTPException(status_code=404, detail="No encontrado")
    return serialize_pedido(p)


@router.post("/", response_model=PedidoProvResponse, status_code=201)
def crear(data: PedidoProvCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    total = 0
    pedido = PedidoProveedor(id_proveedor=data.id_proveedor, fecha=data.fecha, tiempo_entrega=data.tiempo_entrega, estado="pendiente")
    db.add(pedido)
    db.flush()
    for d in data.detalles:
        subtotal = d.cantidad * d.precio_unitario
        total += subtotal
        detalle = DetallePedidoProveedor(
            id_pedido_proveedor=pedido.id_pedido_proveedor,
            id_producto_proveedor=d.id_producto_proveedor,
            cantidad=d.cantidad, precio_unitario=d.precio_unitario, subtotal=subtotal
        )
        db.add(detalle)
    pedido.total = total
    db.commit()
    db.refresh(pedido)
    return serialize_pedido(pedido)


@router.put("/{id}/estado")
def cambiar_estado(id: int, data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    pedido = db.query(PedidoProveedor).filter(PedidoProveedor.id_pedido_proveedor == id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="No encontrado")
    pedido.estado = data.get("estado", pedido.estado)
    db.commit()
    return {"detail": "Estado actualizado"}


@router.put("/{id}/recibir")
def recibir(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    pedido = db.query(PedidoProveedor).filter(PedidoProveedor.id_pedido_proveedor == id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="No encontrado")
    if pedido.estado == "recibido":
        raise HTTPException(status_code=400, detail="Ya fue recibido")
    almacen_recepcion = db.query(Almacen).filter(Almacen.tipo_almacen == "recepcion").first()
    if not almacen_recepcion:
        raise HTTPException(status_code=400, detail="No hay almacen de recepcion configurado")
    for d in pedido.detalles:
        inv = db.query(InventarioProveedor).filter(
            InventarioProveedor.id_producto_proveedor == d.id_producto_proveedor,
            InventarioProveedor.id_almacen == almacen_recepcion.id_almacen
        ).first()
        if inv:
            inv.stock_actual += d.cantidad
        else:
            inv = InventarioProveedor(
                id_producto_proveedor=d.id_producto_proveedor,
                id_almacen=almacen_recepcion.id_almacen,
                stock_actual=d.cantidad, stock_maximo=1000, stock_minimo=0
            )
            db.add(inv)
    pedido.estado = "recibido"
    db.commit()
    return {"detail": "Pedido recibido y stock actualizado"}


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    pedido = db.query(PedidoProveedor).filter(PedidoProveedor.id_pedido_proveedor == id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(pedido)
    db.commit()
    return {"detail": "Eliminado"}
