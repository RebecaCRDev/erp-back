from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.factura import FacturaCompra, LineaFacturaCompra
from app.models.almacen import InventarioProveedor
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/facturas-compra", tags=["Facturas Compra"])


def serialize(f):
    return {
        "id_factura_compra": f.id_factura_compra,
        "numero_factura_proveedor": f.numero_factura_proveedor,
        "id_proveedor": f.id_proveedor,
        "proveedor_nombre": f.proveedor.nombre if f.proveedor else None,
        "id_almacen": f.id_almacen,
        "almacen_nombre": f.almacen.nombre if f.almacen else None,
        "fecha_factura": str(f.fecha_factura),
        "total": float(f.total),
        "lineas": [
            {
                "id_linea": l.id_linea,
                "numero_linea": l.numero_linea,
                "id_producto_proveedor": l.id_producto_proveedor,
                "producto_nombre": l.producto_proveedor.nombre if l.producto_proveedor else None,
                "cantidad": l.cantidad,
                "precio_compra": float(l.precio_compra),
                "importe": float(l.importe),
            } for l in f.lineas
        ]
    }


@router.get("/", response_model=dict)
def listar(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    id_proveedor: int = Query(None),
    fecha_desde: str = Query(None),
    fecha_hasta: str = Query(None),
    numero_factura: str = Query(None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(FacturaCompra)
    if id_proveedor:
        query = query.filter(FacturaCompra.id_proveedor == id_proveedor)
    if fecha_desde:
        query = query.filter(FacturaCompra.fecha_factura >= fecha_desde)
    if fecha_hasta:
        query = query.filter(FacturaCompra.fecha_factura <= fecha_hasta)
    if numero_factura:
        query = query.filter(FacturaCompra.numero_factura_proveedor.ilike(f"%{numero_factura}%"))
    total = query.count()
    items = query.order_by(FacturaCompra.id_factura_compra.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(f) for f in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}")
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(FacturaCompra).filter(FacturaCompra.id_factura_compra == id).first()
    if not f:
        raise HTTPException(status_code=404, detail="No encontrada")
    return serialize(f)


@router.post("/", status_code=201)
def crear(data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if not data.get("numero_factura_proveedor") or not data.get("id_proveedor") or not data.get("id_almacen") or not data.get("lineas"):
        raise HTTPException(status_code=400, detail="Faltan campos obligatorios")

    total = 0
    factura = FacturaCompra(
        numero_factura_proveedor=data["numero_factura_proveedor"],
        id_proveedor=data["id_proveedor"],
        id_almacen=data["id_almacen"],
        fecha_factura=data.get("fecha_factura"),
    )
    db.add(factura)
    db.flush()

    for i, linea in enumerate(data["lineas"]):
        importe = linea["cantidad"] * linea["precio_compra"]
        total += importe
        nueva_linea = LineaFacturaCompra(
            id_factura_compra=factura.id_factura_compra,
            numero_linea=i + 1,
            id_producto_proveedor=linea["id_producto_proveedor"],
            cantidad=linea["cantidad"],
            precio_compra=linea["precio_compra"],
            importe=importe,
        )
        db.add(nueva_linea)

        inv = db.query(InventarioProveedor).filter(
            InventarioProveedor.id_producto_proveedor == linea["id_producto_proveedor"],
            InventarioProveedor.id_almacen == data["id_almacen"]
        ).first()
        if inv:
            inv.stock_actual += linea["cantidad"]
        else:
            inv = InventarioProveedor(
                id_producto_proveedor=linea["id_producto_proveedor"],
                id_almacen=data["id_almacen"],
                stock_actual=linea["cantidad"], stock_maximo=1000, stock_minimo=0
            )
            db.add(inv)

    factura.total = total
    db.commit()
    db.refresh(factura)
    return serialize(factura)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    factura = db.query(FacturaCompra).filter(FacturaCompra.id_factura_compra == id).first()
    if not factura:
        raise HTTPException(status_code=404, detail="No encontrada")

    for linea in factura.lineas:
        inv = db.query(InventarioProveedor).filter(
            InventarioProveedor.id_producto_proveedor == linea.id_producto_proveedor,
            InventarioProveedor.id_almacen == factura.id_almacen
        ).first()
        if inv:
            inv.stock_actual = max(0, inv.stock_actual - linea.cantidad)

    db.delete(factura)
    db.commit()
    return {"detail": "Factura eliminada y stock revertido"}
