from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.config_costes import ConfigCostesPrenda
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/config-costes", tags=["Config Costes"])


def serialize(c):
    return {
        "id_config": c.id_config,
        "tipo_prenda": c.tipo_prenda,
        "concepto": c.concepto,
        "tipo_componente": c.tipo_componente,
        "cantidad": float(c.cantidad),
        "precio_coste": float(c.precio_coste),
    }


@router.get("/")
def listar(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(ConfigCostesPrenda).order_by(ConfigCostesPrenda.tipo_prenda, ConfigCostesPrenda.id_config).all()
    return [serialize(c) for c in items]


@router.get("/tipo/{tipo_prenda}")
def por_tipo(tipo_prenda: str, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(ConfigCostesPrenda).filter(ConfigCostesPrenda.tipo_prenda == tipo_prenda).all()
    return [serialize(c) for c in items]


@router.post("/", status_code=201)
def crear(data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    nuevo = ConfigCostesPrenda(
        tipo_prenda=data["tipo_prenda"],
        concepto=data["concepto"],
        tipo_componente=data.get("tipo_componente", "S"),
        cantidad=data.get("cantidad", 1),
        precio_coste=data["precio_coste"],
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return serialize(nuevo)


@router.put("/{id}")
def actualizar(id: int, data: dict, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    item = db.query(ConfigCostesPrenda).filter(ConfigCostesPrenda.id_config == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    for k, v in data.items():
        if hasattr(item, k):
            setattr(item, k, v)
    db.commit()
    return serialize(item)


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    item = db.query(ConfigCostesPrenda).filter(ConfigCostesPrenda.id_config == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado"}
