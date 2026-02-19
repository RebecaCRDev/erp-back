from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.usuario import Usuario, PermisoUsuario
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate, UsuarioResponse, Modulo
from app.utils.security import hash_password, require_admin

router = APIRouter(prefix="/api/usuarios", tags=["Usuarios"])

TODOS_LOS_MODULOS = [m.value for m in Modulo]


@router.get("/", response_model=dict)
def listar_usuarios(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query("", max_length=200),
    current_user: Usuario = Depends(require_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Usuario)
    if search:
        query = query.filter(
            (Usuario.nombre.ilike(f"%{search}%")) |
            (Usuario.email.ilike(f"%{search}%"))
        )
    total = query.count()
    usuarios = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        "data": [UsuarioResponse.model_validate(u) for u in usuarios],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }


@router.get("/{id_usuario}", response_model=UsuarioResponse)
def obtener_usuario(
    id_usuario: int,
    current_user: Usuario = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(Usuario).filter(Usuario.id_usuario == id_usuario).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


@router.post("/", response_model=UsuarioResponse, status_code=201)
def crear_usuario(
    data: UsuarioCreate,
    current_user: Usuario = Depends(require_admin),
    db: Session = Depends(get_db)
):
    existe = db.query(Usuario).filter(Usuario.email == data.email).first()
    if existe:
        raise HTTPException(status_code=400, detail="El email ya esta registrado")
    nuevo = Usuario(
        nombre=data.nombre,
        email=data.email,
        password_hash=hash_password(data.password),
        rol=data.rol,
        estado="activo"
    )
    db.add(nuevo)
    db.flush()
    if data.rol == "usuario":
        if data.permisos:
            for p in data.permisos:
                permiso = PermisoUsuario(id_usuario=nuevo.id_usuario, modulo=p.modulo, nivel=p.nivel)
                db.add(permiso)
        else:
            for modulo in TODOS_LOS_MODULOS:
                permiso = PermisoUsuario(id_usuario=nuevo.id_usuario, modulo=modulo, nivel="ver")
                db.add(permiso)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.put("/{id_usuario}", response_model=UsuarioResponse)
def actualizar_usuario(
    id_usuario: int,
    data: UsuarioUpdate,
    current_user: Usuario = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(Usuario).filter(Usuario.id_usuario == id_usuario).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if data.nombre is not None:
        user.nombre = data.nombre
    if data.email is not None:
        existe = db.query(Usuario).filter(Usuario.email == data.email, Usuario.id_usuario != id_usuario).first()
        if existe:
            raise HTTPException(status_code=400, detail="El email ya esta registrado")
        user.email = data.email
    if data.password is not None:
        user.password_hash = hash_password(data.password)
    if data.estado is not None:
        user.estado = data.estado
    if data.permisos is not None:
        db.query(PermisoUsuario).filter(PermisoUsuario.id_usuario == id_usuario).delete()
        for p in data.permisos:
            permiso = PermisoUsuario(id_usuario=id_usuario, modulo=p.modulo, nivel=p.nivel)
            db.add(permiso)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{id_usuario}")
def eliminar_usuario(
    id_usuario: int,
    current_user: Usuario = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(Usuario).filter(Usuario.id_usuario == id_usuario).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id_usuario == current_user.id_usuario:
        raise HTTPException(status_code=400, detail="No puedes eliminar tu propio usuario")
    db.delete(user)
    db.commit()
    return {"detail": "Usuario eliminado correctamente"}
