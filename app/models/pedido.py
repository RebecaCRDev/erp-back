from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, DECIMAL, Date, text
from sqlalchemy.orm import relationship
from app.database import Base


class PedidoProveedor(Base):
    __tablename__ = "pedido_proveedor"
    id_pedido_proveedor = Column(Integer, primary_key=True, autoincrement=True)
    id_proveedor = Column(Integer, ForeignKey("proveedor.id_proveedor"), nullable=False)
    fecha = Column(Date, nullable=False)
    tiempo_entrega = Column(String(100))
    estado = Column(Enum("pendiente", "enviado", "recibido", "cancelado"), default="pendiente")
    total = Column(DECIMAL(12, 2), default=0)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    proveedor = relationship("Proveedor")
    detalles = relationship("DetallePedidoProveedor", back_populates="pedido", cascade="all, delete-orphan")


class DetallePedidoProveedor(Base):
    __tablename__ = "detalle_pedido_proveedor"
    id_detalle = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido_proveedor = Column(Integer, ForeignKey("pedido_proveedor.id_pedido_proveedor", ondelete="CASCADE"), nullable=False)
    id_producto_proveedor = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(DECIMAL(10, 2), nullable=False)
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    pedido = relationship("PedidoProveedor", back_populates="detalles")
    producto_proveedor = relationship("ProductoProveedor")


class PedidoCliente(Base):
    __tablename__ = "pedido_cliente"
    id_pedido_cliente = Column(Integer, primary_key=True, autoincrement=True)
    id_cliente = Column(Integer, ForeignKey("cliente.id_cliente"), nullable=False)
    fecha = Column(Date, nullable=False)
    estado = Column(Enum("pendiente", "procesando", "enviado", "entregado", "cancelado"), default="pendiente")
    total = Column(DECIMAL(12, 2), default=0)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    cliente = relationship("Cliente")
    detalles = relationship("DetallePedidoCliente", back_populates="pedido", cascade="all, delete-orphan")


class DetallePedidoCliente(Base):
    __tablename__ = "detalle_pedido_cliente"
    id_detalle = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido_cliente = Column(Integer, ForeignKey("pedido_cliente.id_pedido_cliente", ondelete="CASCADE"), nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(DECIMAL(10, 2), nullable=False)
    impuestos = Column(DECIMAL(10, 2), default=0)
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    pedido = relationship("PedidoCliente", back_populates="detalles")
    producto = relationship("Producto")
