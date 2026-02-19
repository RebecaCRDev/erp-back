from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.producto import Producto
from app.schemas.producto import ProductoCreate, ProductoUpdate, ProductoResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/productos", tags=["Productos"])


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), search: str = Query("", max_length=200), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Producto).options(joinedload(Producto.producto_proveedor))
    if search:
        query = query.filter(Producto.nombre.ilike(f"%{search}%"))
    total = query.count()
    items = query.order_by(Producto.id_producto.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [ProductoResponse.model_validate(i) for i in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/{id}", response_model=ProductoResponse)
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Producto).options(joinedload(Producto.producto_proveedor)).filter(Producto.id_producto == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    return item


@router.post("/", response_model=ProductoResponse, status_code=201)
def crear(data: ProductoCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    nuevo = Producto(**data.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return db.query(Producto).options(joinedload(Producto.producto_proveedor)).filter(Producto.id_producto == nuevo.id_producto).first()


@router.put("/{id}", response_model=ProductoResponse)
def actualizar(id: int, data: ProductoUpdate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Producto).filter(Producto.id_producto == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(item, k, v)
    db.commit()
    return db.query(Producto).options(joinedload(Producto.producto_proveedor)).filter(Producto.id_producto == id).first()


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo el administrador puede eliminar")
    item = db.query(Producto).filter(Producto.id_producto == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado correctamente"}
