from pydantic import BaseModel
from typing import Optional


class ProductoProveedorCreate(BaseModel):
    id_proveedor: int
    nombre: str
    tipo_prenda: str
    talla: str
    color: Optional[str] = None
    precio_compra: float
    descripcion: Optional[str] = None
    estado: str = "activo"


class ProductoProveedorUpdate(BaseModel):
    id_proveedor: Optional[int] = None
    nombre: Optional[str] = None
    tipo_prenda: Optional[str] = None
    talla: Optional[str] = None
    color: Optional[str] = None
    precio_compra: Optional[float] = None
    descripcion: Optional[str] = None
    estado: Optional[str] = None


class ProveedorSimple(BaseModel):
    id_proveedor: int
    nombre: str
    class Config:
        from_attributes = True


class ProductoProveedorResponse(BaseModel):
    id_producto_proveedor: int
    id_proveedor: int
    nombre: str
    tipo_prenda: str
    talla: str
    color: Optional[str] = None
    precio_compra: float
    descripcion: Optional[str] = None
    estado: str
    proveedor: Optional[ProveedorSimple] = None
    class Config:
        from_attributes = True


class ProductoCreate(BaseModel):
    id_producto_proveedor: int
    nombre: str
    tipo_prenda: str
    talla: str
    color: Optional[str] = None
    precio_venta: float
    descripcion: Optional[str] = None
    estado: str = "activo"


class ProductoUpdate(BaseModel):
    id_producto_proveedor: Optional[int] = None
    nombre: Optional[str] = None
    tipo_prenda: Optional[str] = None
    talla: Optional[str] = None
    color: Optional[str] = None
    precio_venta: Optional[float] = None
    descripcion: Optional[str] = None
    estado: Optional[str] = None


class ProdProvSimple(BaseModel):
    id_producto_proveedor: int
    nombre: str
    class Config:
        from_attributes = True


class ProductoResponse(BaseModel):
    id_producto: int
    id_producto_proveedor: int
    nombre: str
    tipo_prenda: str
    talla: str
    color: Optional[str] = None
    precio_venta: float
    descripcion: Optional[str] = None
    estado: str
    producto_proveedor: Optional[ProdProvSimple] = None
    class Config:
        from_attributes = True
