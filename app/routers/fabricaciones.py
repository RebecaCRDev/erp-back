from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database import get_db
from app.models.fabricacion import Escandallo, Fabricacion
from app.models.producto import Producto, ProductoProveedor
from app.models.almacen import InventarioProveedor, InventarioProducto
from app.models.factura import LineaFacturaCompra
from app.utils.security import get_current_user
from app.models.usuario import Usuario
import math

router = APIRouter(prefix="/api/fabricaciones", tags=["Fabricaciones"])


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


def serialize(f):
    return {
        "id_fabricacion": f.id_fabricacion,
        "id_producto": f.id_producto,
        "producto_nombre": f.producto.nombre if f.producto else None,
        "id_usuario": f.id_usuario,
        "empleado_nombre": f.usuario.nombre if f.usuario else None,
        "id_almacen": f.id_almacen,
        "almacen_nombre": f.almacen.nombre if f.almacen else None,
        "cantidad": f.cantidad,
        "fecha": str(f.fecha),
        "coste_total": float(f.coste_total),
    }


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Fabricacion)
    total = query.count()
    items = query.order_by(Fabricacion.id_fabricacion.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(f) for f in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}")
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(Fabricacion).filter(Fabricacion.id_fabricacion == id).first()
    if not f:
        raise HTTPException(status_code=404, detail="No encontrada")
    escandallos = db.query(Escandallo).filter(Escandallo.id_producto == f.id_producto).all()
    componentes = []
    for e in escandallos:
        if e.id_componente:
            nombre = e.componente.nombre if e.componente else str(e.id_componente)
            precio = get_ultimo_precio_compra(db, e.id_componente)
        else:
            nombre = e.concepto_auto or "Coste adicional"
            precio = float(e.precio_coste)
        componentes.append({
            "componente_nombre": nombre,
            "cantidad_por_unidad": float(e.cantidad),
            "cantidad_total": float(e.cantidad) * f.cantidad,
            "tipo_componente": e.tipo_componente,
            "precio_coste": precio,
        })
    return {**serialize(f), "componentes": componentes}


@router.post("/", status_code=201)
def fabricar(data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    id_producto = data.get("id_producto")
    cantidad = data.get("cantidad", 0)
    id_almacen = data.get("id_almacen")
    fecha = data.get("fecha")

    if not id_producto or not cantidad or not id_almacen or not fecha:
        raise HTTPException(status_code=400, detail="Faltan campos obligatorios")

    producto = db.query(Producto).filter(Producto.id_producto == id_producto).first()
    if not producto or producto.tipo_producto != "compuesto":
        raise HTTPException(status_code=400, detail="El producto debe ser compuesto para fabricar")

    escandallos = db.query(Escandallo).filter(Escandallo.id_producto == id_producto).all()
    if not escandallos:
        raise HTTPException(status_code=400, detail="El producto no tiene escandallo definido")

    coste_total = 0
    # Validar stock de componentes fisicos
    for e in escandallos:
        if e.tipo_componente == "P" and e.id_componente:
            cantidad_necesaria = math.ceil(float(e.cantidad) * cantidad)
            inv = db.query(InventarioProveedor).filter(
                InventarioProveedor.id_producto_proveedor == e.id_componente,
                InventarioProveedor.id_almacen == id_almacen
            ).first()
            disponible = inv.stock_actual if inv else 0
            if disponible < cantidad_necesaria:
                nombre = e.componente.nombre if e.componente else str(e.id_componente)
                raise HTTPException(status_code=400, detail=f"Stock insuficiente de {nombre}. Necesitas {cantidad_necesaria}, disponible: {disponible}")

    # Calcular costes y descontar stock
    for e in escandallos:
        if e.id_componente:
            precio = get_ultimo_precio_compra(db, e.id_componente)
        else:
            precio = float(e.precio_coste)

        coste_total += precio * float(e.cantidad) * cantidad

        if e.tipo_componente == "P" and e.id_componente:
            cantidad_necesaria = math.ceil(float(e.cantidad) * cantidad)
            inv = db.query(InventarioProveedor).filter(
                InventarioProveedor.id_producto_proveedor == e.id_componente,
                InventarioProveedor.id_almacen == id_almacen
            ).first()
            inv.stock_actual -= cantidad_necesaria

    inv_producto = db.query(InventarioProducto).filter(
        InventarioProducto.id_producto == id_producto,
        InventarioProducto.id_almacen == id_almacen
    ).first()
    if inv_producto:
        inv_producto.stock_actual += cantidad
    else:
        inv_producto = InventarioProducto(
            id_producto=id_producto, id_almacen=id_almacen,
            stock_actual=cantidad, stock_maximo=1000, stock_minimo=0
        )
        db.add(inv_producto)

    fabricacion = Fabricacion(
        id_producto=id_producto, id_usuario=current_user.id_usuario,
        id_almacen=id_almacen, cantidad=cantidad, fecha=fecha, coste_total=coste_total,
    )
    db.add(fabricacion)
    db.commit()
    db.refresh(fabricacion)
    return serialize(fabricacion)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    f = db.query(Fabricacion).filter(Fabricacion.id_fabricacion == id).first()
    if not f:
        raise HTTPException(status_code=404, detail="No encontrada")

    escandallos = db.query(Escandallo).filter(Escandallo.id_producto == f.id_producto).all()
    for e in escandallos:
        if e.tipo_componente == "P" and e.id_componente:
            cantidad_devolver = math.ceil(float(e.cantidad) * f.cantidad)
            inv = db.query(InventarioProveedor).filter(
                InventarioProveedor.id_producto_proveedor == e.id_componente,
                InventarioProveedor.id_almacen == f.id_almacen
            ).first()
            if inv:
                inv.stock_actual += cantidad_devolver

    inv_producto = db.query(InventarioProducto).filter(
        InventarioProducto.id_producto == f.id_producto,
        InventarioProducto.id_almacen == f.id_almacen
    ).first()
    if inv_producto:
        inv_producto.stock_actual = max(0, inv_producto.stock_actual - f.cantidad)

    db.delete(f)
    db.commit()
    return {"detail": "Fabricacion eliminada y stock revertido"}
