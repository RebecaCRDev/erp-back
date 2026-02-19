from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.factura import FacturaVenta, LineaFacturaVenta
from app.models.almacen import InventarioProducto
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/facturas-venta", tags=["Facturas Venta"])


def serialize(f):
    return {
        "id_factura_venta": f.id_factura_venta,
        "id_cliente": f.id_cliente,
        "cliente_nombre": f.cliente.nombre if f.cliente else None,
        "id_almacen": f.id_almacen,
        "almacen_nombre": f.almacen.nombre if f.almacen else None,
        "fecha_factura": str(f.fecha_factura),
        "total": float(f.total),
        "lineas": [
            {
                "id_linea": l.id_linea,
                "numero_linea": l.numero_linea,
                "id_producto": l.id_producto,
                "producto_nombre": l.producto.nombre if l.producto else None,
                "cantidad": l.cantidad,
                "precio_venta": float(l.precio_venta),
                "importe": float(l.importe),
            } for l in f.lineas
        ]
    }


@router.get("/", response_model=dict)
def listar(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    id_cliente: int = Query(None),
    fecha_desde: str = Query(None),
    fecha_hasta: str = Query(None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(FacturaVenta)
    if id_cliente:
        query = query.filter(FacturaVenta.id_cliente == id_cliente)
    if fecha_desde:
        query = query.filter(FacturaVenta.fecha_factura >= fecha_desde)
    if fecha_hasta:
        query = query.filter(FacturaVenta.fecha_factura <= fecha_hasta)
    total = query.count()
    items = query.order_by(FacturaVenta.id_factura_venta.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(f) for f in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}")
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(FacturaVenta).filter(FacturaVenta.id_factura_venta == id).first()
    if not f:
        raise HTTPException(status_code=404, detail="No encontrada")
    return serialize(f)


@router.post("/", status_code=201)
def crear(data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if not data.get("id_cliente") or not data.get("id_almacen") or not data.get("lineas"):
        raise HTTPException(status_code=400, detail="Faltan campos obligatorios")

    for linea in data["lineas"]:
        inv = db.query(InventarioProducto).filter(
            InventarioProducto.id_producto == linea["id_producto"],
            InventarioProducto.id_almacen == data["id_almacen"]
        ).first()
        disponible = inv.stock_actual if inv else 0
        if disponible < linea["cantidad"]:
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para producto {linea['id_producto']}. Disponible: {disponible}")

    total = 0
    factura = FacturaVenta(
        id_cliente=data["id_cliente"],
        id_almacen=data["id_almacen"],
        fecha_factura=data.get("fecha_factura"),
    )
    db.add(factura)
    db.flush()

    for i, linea in enumerate(data["lineas"]):
        importe = linea["cantidad"] * linea["precio_venta"]
        total += importe
        nueva_linea = LineaFacturaVenta(
            id_factura_venta=factura.id_factura_venta,
            numero_linea=i + 1,
            id_producto=linea["id_producto"],
            cantidad=linea["cantidad"],
            precio_venta=linea["precio_venta"],
            importe=importe,
        )
        db.add(nueva_linea)

        inv = db.query(InventarioProducto).filter(
            InventarioProducto.id_producto == linea["id_producto"],
            InventarioProducto.id_almacen == data["id_almacen"]
        ).first()
        inv.stock_actual -= linea["cantidad"]

    factura.total = total
    db.commit()
    db.refresh(factura)
    return serialize(factura)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    factura = db.query(FacturaVenta).filter(FacturaVenta.id_factura_venta == id).first()
    if not factura:
        raise HTTPException(status_code=404, detail="No encontrada")

    for linea in factura.lineas:
        inv = db.query(InventarioProducto).filter(
            InventarioProducto.id_producto == linea.id_producto,
            InventarioProducto.id_almacen == factura.id_almacen
        ).first()
        if inv:
            inv.stock_actual += linea.cantidad

    db.delete(factura)
    db.commit()
    return {"detail": "Factura eliminada y stock devuelto"}
