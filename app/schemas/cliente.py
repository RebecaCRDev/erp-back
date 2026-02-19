from pydantic import BaseModel
from typing import Optional


class DireccionBase(BaseModel):
    calle: str
    numero: Optional[str] = None
    codigo_postal: str
    ciudad: str
    id_provincia: int


class DireccionResponse(DireccionBase):
    id_direccion: int
    class Config:
        from_attributes = True


class ProvinciaResponse(BaseModel):
    id_provincia: int
    nombre: str
    class Config:
        from_attributes = True


class ClienteCreate(BaseModel):
    nombre: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: str = "activo"
    direccion: Optional[DireccionBase] = None


class ClienteUpdate(BaseModel):
    nombre: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: Optional[str] = None
    direccion: Optional[DireccionBase] = None


class ClienteResponse(BaseModel):
    id_cliente: int
    nombre: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: str
    id_direccion: Optional[int] = None
    direccion: Optional[DireccionResponse] = None

    class Config:
        from_attributes = True
