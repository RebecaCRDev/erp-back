from pydantic import BaseModel
from typing import Optional


class EnvioCreate(BaseModel):
    id_pedido_cliente: int
    id_almacen: Optional[int] = None
    empresa_envio: Optional[str] = None
    codigo_seguimiento: Optional[str] = None
    costo_envio: float = 0
    estado_envio: str = "preparando"
    fecha_envio: Optional[str] = None
    fecha_entrega_estimada: Optional[str] = None

class EnvioUpdate(BaseModel):
    empresa_envio: Optional[str] = None
    codigo_seguimiento: Optional[str] = None
    costo_envio: Optional[float] = None
    estado_envio: Optional[str] = None
    fecha_envio: Optional[str] = None
    fecha_entrega_estimada: Optional[str] = None
    fecha_entrega_real: Optional[str] = None

class EnvioResponse(BaseModel):
    id_envio: int
    id_pedido_cliente: int
    empresa_envio: Optional[str] = None
    codigo_seguimiento: Optional[str] = None
    costo_envio: float
    estado_envio: str
    fecha_envio: Optional[str] = None
    fecha_entrega_estimada: Optional[str] = None
    fecha_entrega_real: Optional[str] = None
    cliente_nombre: Optional[str] = None
    class Config:
        from_attributes = True


class PagoCreate(BaseModel):
    id_pedido_cliente: int
    monto_pago: float
    metodo_pago: str
    estado_pago: str = "pendiente"
    fecha_pago: Optional[str] = None

class PagoUpdate(BaseModel):
    monto_pago: Optional[float] = None
    metodo_pago: Optional[str] = None
    estado_pago: Optional[str] = None
    fecha_pago: Optional[str] = None

class PagoResponse(BaseModel):
    id_pago: int
    id_pedido_cliente: int
    monto_pago: float
    estado_pago: str
    fecha_pago: Optional[str] = None
    metodo_pago: str
    cliente_nombre: Optional[str] = None
    class Config:
        from_attributes = True
