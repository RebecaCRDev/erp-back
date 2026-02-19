from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pago_envio import Envio
from app.schemas.pago_envio import EnvioCreate, EnvioUpdate, EnvioResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/envios", tags=["Envios"])


def serialize(e):
    cliente = e.pedido_cliente.cliente.nombre if e.pedido_cliente and e.pedido_cliente.cliente else None
    return EnvioResponse(
        id_envio=e.id_envio, id_pedido_cliente=e.id_pedido_cliente,
        empresa_envio=e.empresa_envio, codigo_seguimiento=e.codigo_seguimiento,
        costo_envio=float(e.costo_envio or 0), estado_envio=e.estado_envio,
        fecha_envio=str(e.fecha_envio) if e.fecha_envio else None,
        fecha_entrega_estimada=str(e.fecha_entrega_estimada) if e.fecha_entrega_estimada else None,
        fecha_entrega_real=str(e.fecha_entrega_real) if e.fecha_entrega_real else None,
        cliente_nombre=cliente
    )


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Envio)
    total = query.count()
    items = query.order_by(Envio.id_envio.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(e) for e in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.post("/", response_model=EnvioResponse, status_code=201)
def crear(data: EnvioCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    nuevo = Envio(id_pedido_cliente=data.id_pedido_cliente, id_almacen=data.id_almacen, empresa_envio=data.empresa_envio, codigo_seguimiento=data.codigo_seguimiento, costo_envio=data.costo_envio, estado_envio=data.estado_envio, fecha_envio=data.fecha_envio, fecha_entrega_estimada=data.fecha_entrega_estimada)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return serialize(nuevo)


@router.put("/{id}", response_model=EnvioResponse)
def actualizar(id: int, data: EnvioUpdate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Envio).filter(Envio.id_envio == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return serialize(item)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    item = db.query(Envio).filter(Envio.id_envio == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado"}
