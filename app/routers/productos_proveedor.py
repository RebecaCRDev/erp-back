from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.producto import ProductoProveedor
from app.schemas.producto import ProductoProveedorCreate, ProductoProveedorUpdate, ProductoProveedorResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/productos-proveedor", tags=["Productos Proveedor"])


@router.get("/", response_model=dict)
def listar(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), search: str = Query("", max_length=200), current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(ProductoProveedor).options(joinedload(ProductoProveedor.proveedor))
    if search:
        query = query.filter(ProductoProveedor.nombre.ilike(f"%{search}%"))
    total = query.count()
    items = query.order_by(ProductoProveedor.id_producto_proveedor.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"data": [ProductoProveedorResponse.model_validate(i) for i in items], "total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page}


@router.get("/todos", response_model=list)
def listar_todos(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(ProductoProveedor).filter(ProductoProveedor.estado == "activo").all()
    return [ProductoProveedorResponse.model_validate(i) for i in items]


@router.get("/{id}", response_model=ProductoProveedorResponse)
def obtener(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(ProductoProveedor).options(joinedload(ProductoProveedor.proveedor)).filter(ProductoProveedor.id_producto_proveedor == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    return item


@router.post("/", response_model=ProductoProveedorResponse, status_code=201)
def crear(data: ProductoProveedorCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    nuevo = ProductoProveedor(**data.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return db.query(ProductoProveedor).options(joinedload(ProductoProveedor.proveedor)).filter(ProductoProveedor.id_producto_proveedor == nuevo.id_producto_proveedor).first()


@router.put("/{id}", response_model=ProductoProveedorResponse)
def actualizar(id: int, data: ProductoProveedorUpdate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(ProductoProveedor).filter(ProductoProveedor.id_producto_proveedor == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(item, k, v)
    db.commit()
    return db.query(ProductoProveedor).options(joinedload(ProductoProveedor.proveedor)).filter(ProductoProveedor.id_producto_proveedor == id).first()


@router.delete("/{id}")
def eliminar(id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo el administrador puede eliminar")
    item = db.query(ProductoProveedor).filter(ProductoProveedor.id_producto_proveedor == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="No encontrado")
    db.delete(item)
    db.commit()
    return {"detail": "Eliminado correctamente"}
