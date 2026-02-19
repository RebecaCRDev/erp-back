from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.proveedor import Proveedor
from app.models.cliente import Direccion
from app.schemas.proveedor import ProveedorCreate, ProveedorUpdate, ProveedorResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/proveedores", tags=["Proveedores"])


@router.get("/", response_model=dict)
def listar_proveedores(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query("", max_length=200),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Proveedor).options(joinedload(Proveedor.direccion))
    if search:
        query = query.filter(
            (Proveedor.nombre.ilike(f"%{search}%")) |
            (Proveedor.email.ilike(f"%{search}%"))
        )
    total = query.count()
    proveedores = query.order_by(Proveedor.id_proveedor.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {
        "data": [ProveedorResponse.model_validate(p) for p in proveedores],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }


@router.get("/{id_proveedor}", response_model=ProveedorResponse)
def obtener_proveedor(
    id_proveedor: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    prov = db.query(Proveedor).options(joinedload(Proveedor.direccion)).filter(Proveedor.id_proveedor == id_proveedor).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    return prov


@router.post("/", response_model=ProveedorResponse, status_code=201)
def crear_proveedor(
    data: ProveedorCreate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    dir_id = None
    if data.direccion:
        nueva_dir = Direccion(
            calle=data.direccion.calle,
            numero=data.direccion.numero,
            codigo_postal=data.direccion.codigo_postal,
            ciudad=data.direccion.ciudad,
            id_provincia=data.direccion.id_provincia,
        )
        db.add(nueva_dir)
        db.flush()
        dir_id = nueva_dir.id_direccion
    nuevo = Proveedor(
        nombre=data.nombre,
        telefono=data.telefono,
        email=data.email,
        estado=data.estado,
        id_direccion=dir_id,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return db.query(Proveedor).options(joinedload(Proveedor.direccion)).filter(Proveedor.id_proveedor == nuevo.id_proveedor).first()


@router.put("/{id_proveedor}", response_model=ProveedorResponse)
def actualizar_proveedor(
    id_proveedor: int,
    data: ProveedorUpdate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    prov = db.query(Proveedor).filter(Proveedor.id_proveedor == id_proveedor).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    if data.nombre is not None:
        prov.nombre = data.nombre
    if data.telefono is not None:
        prov.telefono = data.telefono
    if data.email is not None:
        prov.email = data.email
    if data.estado is not None:
        prov.estado = data.estado
    if data.direccion:
        if prov.id_direccion:
            dir_obj = db.query(Direccion).filter(Direccion.id_direccion == prov.id_direccion).first()
            if dir_obj:
                dir_obj.calle = data.direccion.calle
                dir_obj.numero = data.direccion.numero
                dir_obj.codigo_postal = data.direccion.codigo_postal
                dir_obj.ciudad = data.direccion.ciudad
                dir_obj.id_provincia = data.direccion.id_provincia
        else:
            nueva_dir = Direccion(
                calle=data.direccion.calle,
                numero=data.direccion.numero,
                codigo_postal=data.direccion.codigo_postal,
                ciudad=data.direccion.ciudad,
                id_provincia=data.direccion.id_provincia,
            )
            db.add(nueva_dir)
            db.flush()
            prov.id_direccion = nueva_dir.id_direccion
    db.commit()
    return db.query(Proveedor).options(joinedload(Proveedor.direccion)).filter(Proveedor.id_proveedor == id_proveedor).first()


@router.delete("/{id_proveedor}")
def eliminar_proveedor(
    id_proveedor: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo el administrador puede eliminar")
    prov = db.query(Proveedor).filter(Proveedor.id_proveedor == id_proveedor).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    db.delete(prov)
    db.commit()
    return {"detail": "Proveedor eliminado correctamente"}
