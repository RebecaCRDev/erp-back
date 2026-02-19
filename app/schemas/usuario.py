from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class NivelPermiso(str, Enum):
    ninguno = "ninguno"
    ver = "ver"
    ver_editar = "ver_editar"


class Modulo(str, Enum):
    dashboard = "dashboard"
    clientes = "clientes"
    proveedores = "proveedores"
    productos = "productos"
    productos_proveedor = "productos_proveedor"
    pedidos_cliente = "pedidos_cliente"
    pedidos_proveedor = "pedidos_proveedor"
    inventario = "inventario"
    envios = "envios"
    pagos = "pagos"
    almacenes = "almacenes"
    usuarios = "usuarios"


class LoginRequest(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    id_usuario: Optional[int] = None
    rol: Optional[str] = None


class PermisoBase(BaseModel):
    modulo: Modulo
    nivel: NivelPermiso = NivelPermiso.ninguno


class PermisoResponse(PermisoBase):
    id_permiso: int

    class Config:
        from_attributes = True


class UsuarioCreate(BaseModel):
    nombre: str
    email: str
    password: str
    rol: str = "usuario"
    permisos: List[PermisoBase] = []


class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    estado: Optional[str] = None
    permisos: Optional[List[PermisoBase]] = None


class UsuarioResponse(BaseModel):
    id_usuario: int
    nombre: str
    email: str
    rol: str
    estado: str
    permisos: List[PermisoResponse] = []

    class Config:
        from_attributes = True


class UsuarioMe(BaseModel):
    id_usuario: int
    nombre: str
    email: str
    rol: str
    estado: str
    permisos: List[PermisoResponse] = []

    class Config:
        from_attributes = True
