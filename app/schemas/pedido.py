from pydantic import BaseModel
from typing import Optional, List


class DetallePedProvCreate(BaseModel):
    id_producto_proveedor: int
    cantidad: int
    precio_unitario: float

class DetallePedProvResponse(BaseModel):
    id_producto_proveedor: int
    cantidad: int
    precio_unitario: float
    subtotal: float
    producto_nombre: Optional[str] = None
    class Config:
        from_attributes = True

class PedidoProvCreate(BaseModel):
    id_proveedor: int
    fecha: str
    tiempo_entrega: Optional[str] = None
    detalles: List[DetallePedProvCreate]

class PedidoProvResponse(BaseModel):
    id_pedido_proveedor: int
    id_proveedor: int
    fecha: str
    tiempo_entrega: Optional[str] = None
    estado: str
    total: float
    proveedor_nombre: Optional[str] = None
    detalles: List[DetallePedProvResponse] = []
    class Config:
        from_attributes = True


class DetallePedCliCreate(BaseModel):
    id_producto: int
    cantidad: int
    precio_unitario: float
    impuestos: float = 0

class DetallePedCliResponse(BaseModel):
    id_producto: int
    cantidad: int
    precio_unitario: float
    impuestos: float
    subtotal: float
    producto_nombre: Optional[str] = None
    class Config:
        from_attributes = True

class PedidoCliCreate(BaseModel):
    id_cliente: int
    fecha: str
    detalles: List[DetallePedCliCreate]

class PedidoCliResponse(BaseModel):
    id_pedido_cliente: int
    id_cliente: int
    fecha: str
    estado: str
    total: float
    cliente_nombre: Optional[str] = None
    detalles: List[DetallePedCliResponse] = []
    class Config:
        from_attributes = True
