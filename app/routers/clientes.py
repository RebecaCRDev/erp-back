from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.cliente import Cliente, Direccion
from app.schemas.cliente import ClienteCreate, ClienteUpdate, ClienteResponse
from app.utils.security import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/api/clientes", tags=["Clientes"])


@router.get("/", response_model=dict)
def listar_clientes(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query("", max_length=200),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Cliente).options(joinedload(Cliente.direccion))
    if search:
        query = query.filter(
            (Cliente.nombre.ilike(f"%{search}%")) |
            (Cliente.email.ilike(f"%{search}%")) |
            (Cliente.telefono.ilike(f"%{search}%"))
        )
    total = query.count()
    clientes = query.order_by(Cliente.id_cliente.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {
        "data": [ClienteResponse.model_validate(c) for c in clientes],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }


@router.get("/{id_cliente}", response_model=ClienteResponse)
def obtener_cliente(
    id_cliente: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cliente = db.query(Cliente).options(joinedload(Cliente.direccion)).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return cliente


@router.post("/", response_model=ClienteResponse, status_code=201)
def crear_cliente(
    data: ClienteCreate,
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

    nuevo = Cliente(
        nombre=data.nombre,
        telefono=data.telefono,
        email=data.email,
        estado=data.estado,
        id_direccion=dir_id,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return db.query(Cliente).options(joinedload(Cliente.direccion)).filter(Cliente.id_cliente == nuevo.id_cliente).first()


@router.put("/{id_cliente}", response_model=ClienteResponse)
def actualizar_cliente(
    id_cliente: int,
    data: ClienteUpdate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cliente = db.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")

    if data.nombre is not None:
        cliente.nombre = data.nombre
    if data.telefono is not None:
        cliente.telefono = data.telefono
    if data.email is not None:
        cliente.email = data.email
    if data.estado is not None:
        cliente.estado = data.estado

    if data.direccion:
        if cliente.id_direccion:
            dir_obj = db.query(Direccion).filter(Direccion.id_direccion == cliente.id_direccion).first()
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
            cliente.id_direccion = nueva_dir.id_direccion

    db.commit()
    return db.query(Cliente).options(joinedload(Cliente.direccion)).filter(Cliente.id_cliente == id_cliente).first()


@router.delete("/{id_cliente}")
def eliminar_cliente(
    id_cliente: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo el administrador puede eliminar")
    cliente = db.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    db.delete(cliente)
    db.commit()
    return {"detail": "Cliente eliminado correctamente"}


@router.get("/provincias/todas", response_model=list)
def listar_provincias(db: Session = Depends(get_db)):
    from app.models.cliente import Provincia
    from app.schemas.cliente import ProvinciaResponse
    provincias = db.query(Provincia).order_by(Provincia.nombre).all()
    return [ProvinciaResponse.model_validate(p) for p in provincias]
