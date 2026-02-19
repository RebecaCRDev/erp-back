from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, DECIMAL, Date, text
from sqlalchemy.orm import relationship
from app.database import Base


class Envio(Base):
    __tablename__ = "envio"
    id_envio = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido_cliente = Column(Integer, ForeignKey("pedido_cliente.id_pedido_cliente"), nullable=False)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=True)
    empresa_envio = Column(String(150))
    codigo_seguimiento = Column(String(100))
    costo_envio = Column(DECIMAL(10, 2), default=0)
    estado_envio = Column(Enum("preparando", "en_transito", "entregado", "devuelto"), default="preparando")
    fecha_envio = Column(Date)
    fecha_entrega_estimada = Column(Date)
    fecha_entrega_real = Column(Date)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    pedido_cliente = relationship("PedidoCliente")
    almacen = relationship("Almacen")


class Pago(Base):
    __tablename__ = "pago"
    id_pago = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido_cliente = Column(Integer, ForeignKey("pedido_cliente.id_pedido_cliente"), nullable=False)
    monto_pago = Column(DECIMAL(12, 2), nullable=False)
    estado_pago = Column(Enum("pendiente", "completado", "fallido", "reembolsado"), default="pendiente")
    fecha_pago = Column(Date)
    metodo_pago = Column(Enum("transferencia", "tarjeta", "efectivo", "paypal", "otro"), nullable=False)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    pedido_cliente = relationship("PedidoCliente")
