from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.almacen import Almacen
from app.schemas.almacen import AlmacenCreate, AlmacenUpdate, AlmacenResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/almacenes", tags=["Almacenes"])


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), search: str = Query("", max_length=200), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Almacen)
    if search:
        query = query.filter(Almacen.nombre.ilike(f"%{search}%"))
    total = query.count()
    items = query.order_by(Almacen.id_almacen).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [AlmacenResponse.model_validate(i) for i in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/todos")
def listar_todos(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    return [AlmacenResponse.model_validate(a) for a in db.query(Almacen).all()]


@router.post("/", response_model=AlmacenResponse, status_code=201)
def crear(data: AlmacenCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    nuevo = Almacen(nombre=data.nombre, tipo_almacen=data.tipo_almacen, capacidad=data.capacidad)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.put("/{id}", response_model=AlmacenResponse)
def actualizar(id: int, data: AlmacenUpdate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Almacen).filter(Almacen.id_almacen == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    item = db.query(Almacen).filter(Almacen.id_almacen == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado"}
