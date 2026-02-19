from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.almacen import Transformacion, InventarioProveedor, InventarioProducto
from app.schemas.almacen import TransformacionCreate, TransformacionResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/transformaciones", tags=["Transformaciones"])


def serialize_trans(t):
    return TransformacionResponse(
        id_transformacion=t.id_transformacion, id_producto_proveedor=t.id_producto_proveedor,
        id_producto=t.id_producto, id_almacen_origen=t.id_almacen_origen, id_almacen_destino=t.id_almacen_destino,
        cantidad=t.cantidad, fecha=str(t.fecha), estado=t.estado, notas=t.notas,
        producto_proveedor_nombre=t.producto_proveedor.nombre if t.producto_proveedor else None,
        producto_nombre=t.producto.nombre if t.producto else None,
        almacen_origen_nombre=t.almacen_origen.nombre if t.almacen_origen else None,
        almacen_destino_nombre=t.almacen_destino.nombre if t.almacen_destino else None,
    )


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Transformacion)
    total = query.count()
    items = query.order_by(Transformacion.id_transformacion.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize_trans(t) for t in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.post("/", response_model=TransformacionResponse, status_code=201)
def crear(data: TransformacionCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    inv_orig = db.query(InventarioProveedor).filter(
        InventarioProveedor.id_producto_proveedor == data.id_producto_proveedor,
        InventarioProveedor.id_almacen == data.id_almacen_origen
    ).first()
    if not inv_orig or inv_orig.stock_actual < data.cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente en almacen origen. Disponible: " + str(inv_orig.stock_actual if inv_orig else 0))

    inv_orig.stock_actual -= data.cantidad

    inv_dest = db.query(InventarioProducto).filter(
        InventarioProducto.id_producto == data.id_producto,
        InventarioProducto.id_almacen == data.id_almacen_destino
    ).first()
    if inv_dest:
        inv_dest.stock_actual += data.cantidad
    else:
        inv_dest = InventarioProducto(
            id_producto=data.id_producto, id_almacen=data.id_almacen_destino,
            stock_actual=data.cantidad, stock_maximo=1000, stock_minimo=0
        )
        db.add(inv_dest)

    nueva = Transformacion(
        id_producto_proveedor=data.id_producto_proveedor, id_producto=data.id_producto,
        id_almacen_origen=data.id_almacen_origen, id_almacen_destino=data.id_almacen_destino,
        cantidad=data.cantidad, fecha=data.fecha, estado="completada", notas=data.notas
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return serialize_trans(nueva)
