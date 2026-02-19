from pydantic import BaseModel
from typing import Optional
from app.schemas.cliente import DireccionBase, DireccionResponse


class ProveedorCreate(BaseModel):
    nombre: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: str = "activo"
    direccion: Optional[DireccionBase] = None


class ProveedorUpdate(BaseModel):
    nombre: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: Optional[str] = None
    direccion: Optional[DireccionBase] = None


class ProveedorResponse(BaseModel):
    id_proveedor: int
    nombre: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: str
    id_direccion: Optional[int] = None
    direccion: Optional[DireccionResponse] = None
    class Config:
        from_attributes = True
