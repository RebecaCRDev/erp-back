from pydantic import BaseModel
from typing import Optional


class AlmacenCreate(BaseModel):
    nombre: str
    tipo_almacen: str
    capacidad: int = 0

class AlmacenUpdate(BaseModel):
    nombre: Optional[str] = None
    tipo_almacen: Optional[str] = None
    capacidad: Optional[int] = None

class AlmacenResponse(BaseModel):
    id_almacen: int
    nombre: str
    tipo_almacen: str
    capacidad: int
    class Config:
        from_attributes = True


class InvProveedorResponse(BaseModel):
    id_producto_proveedor: int
    id_almacen: int
    stock_actual: int
    stock_maximo: int
    stock_minimo: int
    producto_nombre: Optional[str] = None
    almacen_nombre: Optional[str] = None
    class Config:
        from_attributes = True


class InvProductoResponse(BaseModel):
    id_producto: int
    id_almacen: int
    stock_actual: int
    stock_maximo: int
    stock_minimo: int
    producto_nombre: Optional[str] = None
    almacen_nombre: Optional[str] = None
    class Config:
        from_attributes = True


class TransformacionCreate(BaseModel):
    id_producto_proveedor: int
    id_producto: int
    id_almacen_origen: int
    id_almacen_destino: int
    cantidad: int
    fecha: str
    notas: Optional[str] = None

class TransformacionResponse(BaseModel):
    id_transformacion: int
    id_producto_proveedor: int
    id_producto: int
    id_almacen_origen: int
    id_almacen_destino: int
    cantidad: int
    fecha: str
    estado: str
    notas: Optional[str] = None
    producto_proveedor_nombre: Optional[str] = None
    producto_nombre: Optional[str] = None
    almacen_origen_nombre: Optional[str] = None
    almacen_destino_nombre: Optional[str] = None
    class Config:
        from_attributes = True
