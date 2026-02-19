from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.almacen import InventarioProveedor, InventarioProducto
from app.schemas.almacen import InvProveedorResponse, InvProductoResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/inventario", tags=["Inventario"])


@router.get("/proveedor", response_model=dict)
def inv_proveedor(page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(InventarioProveedor)
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    data = []
    for i in items:
        d = InvProveedorResponse(
            id_producto_proveedor=i.id_producto_proveedor, id_almacen=i.id_almacen,
            stock_actual=i.stock_actual, stock_maximo=i.stock_maximo, stock_minimo=i.stock_minimo,
            producto_nombre=i.producto_proveedor.nombre if i.producto_proveedor else None,
            almacen_nombre=i.almacen.nombre if i.almacen else None,
        )
        data.append(d)
    return {"data": data, "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/producto", response_model=dict)
def inv_producto(page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(InventarioProducto)
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    data = []
    for i in items:
        d = InvProductoResponse(
            id_producto=i.id_producto, id_almacen=i.id_almacen,
            stock_actual=i.stock_actual, stock_maximo=i.stock_maximo, stock_minimo=i.stock_minimo,
            producto_nombre=i.producto.nombre if i.producto else None,
            almacen_nombre=i.almacen.nombre if i.almacen else None,
        )
        data.append(d)
    return {"data": data, "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}
