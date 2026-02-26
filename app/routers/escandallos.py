from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database import get_db
from app.models.fabricacion import Escandallo
from app.models.producto import Producto, ProductoProveedor
from app.models.factura import LineaFacturaCompra
from app.models.config_costes import ConfigCostesPrenda
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/escandallos", tags=["Escandallos"])


def get_ultimo_precio_compra(db, id_producto_proveedor):
    linea = db.query(LineaFacturaCompra).filter(
        LineaFacturaCompra.id_producto_proveedor == id_producto_proveedor
    ).order_by(desc(LineaFacturaCompra.id_linea)).first()
    if linea:
        return float(linea.precio_compra)
    prod = db.query(ProductoProveedor).filter(ProductoProveedor.id_producto_proveedor == id_producto_proveedor).first()
    if prod:
        return float(prod.precio_compra)
    return 0


def serialize(e, db):
    precio_actual = get_ultimo_precio_compra(db, e.id_componente) if e.id_componente else float(e.precio_coste)
    return {
        "id_escandallo": e.id_escandallo,
        "id_producto": e.id_producto,
        "producto_nombre": e.producto.nombre if e.producto else None,
        "id_componente": e.id_componente,
        "componente_nombre": e.componente.nombre if e.componente else e.concepto_auto,
        "cantidad": float(e.cantidad),
        "tipo_componente": e.tipo_componente,
        "precio_coste": precio_actual if e.id_componente else float(e.precio_coste),
        "precio_manual": float(e.precio_coste),
        "es_auto": e.concepto_auto is not None,
        "concepto_auto": e.concepto_auto,
    }


@router.get("/producto/{id_producto}")
def listar_por_producto(id_producto: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Escandallo).filter(Escandallo.id_producto == id_producto).all()
    return [serialize(e, db) for e in items]


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Escandallo)
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(e, db) for e in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.post("/auto-generar/{id_producto}", status_code=201)
def auto_generar(id_producto: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    producto = db.query(Producto).filter(Producto.id_producto == id_producto).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    # Marcar como compuesto
    if producto.tipo_producto != "compuesto":
        producto.tipo_producto = "compuesto"

    # Añadir materia prima base si tiene producto proveedor y no esta ya
    if producto.id_producto_proveedor:
        existe_base = db.query(Escandallo).filter(
            Escandallo.id_producto == id_producto,
            Escandallo.id_componente == producto.id_producto_proveedor
        ).first()
        if not existe_base:
            esc_base = Escandallo(
                id_producto=id_producto,
                id_componente=producto.id_producto_proveedor,
                cantidad=1,
                tipo_componente="P",
                precio_coste=0,
                concepto_auto=None,
            )
            db.add(esc_base)

    # Añadir costes automaticos segun tipo de prenda
    costes = db.query(ConfigCostesPrenda).filter(ConfigCostesPrenda.tipo_prenda == producto.tipo_prenda).all()
    for c in costes:
        existe = db.query(Escandallo).filter(
            Escandallo.id_producto == id_producto,
            Escandallo.concepto_auto == c.concepto
        ).first()
        if not existe:
            esc = Escandallo(
                id_producto=id_producto,
                id_componente=None,
                cantidad=float(c.cantidad),
                tipo_componente=c.tipo_componente,
                precio_coste=float(c.precio_coste),
                concepto_auto=c.concepto,
            )
            db.add(esc)

    db.commit()

    items = db.query(Escandallo).filter(Escandallo.id_producto == id_producto).all()
    return [serialize(e, db) for e in items]


@router.post("/", status_code=201)
def crear(data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    producto = db.query(Producto).filter(Producto.id_producto == data.get("id_producto")).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if producto.tipo_producto != "compuesto":
        producto.tipo_producto = "compuesto"

    if data.get("id_componente"):
        existe = db.query(Escandallo).filter(
            Escandallo.id_producto == data["id_producto"],
            Escandallo.id_componente == data["id_componente"]
        ).first()
        if existe:
            raise HTTPException(status_code=400, detail="Este componente ya esta en el escandallo")

    precio_auto = get_ultimo_precio_compra(db, data["id_componente"]) if data.get("id_componente") else 0

    escandallo = Escandallo(
        id_producto=data["id_producto"],
        id_componente=data.get("id_componente"),
        cantidad=data["cantidad"],
        tipo_componente=data.get("tipo_componente", "P"),
        precio_coste=data.get("precio_coste", precio_auto),
        concepto_auto=data.get("concepto_auto"),
    )
    db.add(escandallo)
    db.commit()
    db.refresh(escandallo)
    return serialize(escandallo, db)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    e = db.query(Escandallo).filter(Escandallo.id_escandallo == id).first()
    if not e:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(e)
    db.commit()
    return {"detail": "Componente eliminado del escandallo"}
