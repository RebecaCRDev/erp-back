from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pago_envio import Pago
from app.schemas.pago_envio import PagoCreate, PagoUpdate, PagoResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/pagos", tags=["Pagos"])


def serialize(p):
    cliente = p.pedido_cliente.cliente.nombre if p.pedido_cliente and p.pedido_cliente.cliente else None
    return PagoResponse(
        id_pago=p.id_pago, id_pedido_cliente=p.id_pedido_cliente,
        monto_pago=float(p.monto_pago), estado_pago=p.estado_pago,
        fecha_pago=str(p.fecha_pago) if p.fecha_pago else None,
        metodo_pago=p.metodo_pago, cliente_nombre=cliente
    )


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Pago)
    total = query.count()
    items = query.order_by(Pago.id_pago.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [serialize(p) for p in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.post("/", response_model=PagoResponse, status_code=201)
def crear(data: PagoCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    nuevo = Pago(id_pedido_cliente=data.id_pedido_cliente, monto_pago=data.monto_pago, metodo_pago=data.metodo_pago, estado_pago=data.estado_pago, fecha_pago=data.fecha_pago)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return serialize(nuevo)


@router.put("/{id}", response_model=PagoResponse)
def actualizar(id: int, data: PagoUpdate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Pago).filter(Pago.id_pago == id).first()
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
    item = db.query(Pago).filter(Pago.id_pago == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado"}
