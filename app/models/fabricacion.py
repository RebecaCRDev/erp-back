from sqlalchemy import Column, Integer, String, DECIMAL, Date, TIMESTAMP, ForeignKey, Enum, text
from sqlalchemy.orm import relationship
from app.database import Base


class Escandallo(Base):
    __tablename__ = "escandallo"
    id_escandallo = Column(Integer, primary_key=True, autoincrement=True)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    id_componente = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), nullable=True)
    cantidad = Column(DECIMAL(10, 3), nullable=False)
    tipo_componente = Column(Enum("P", "S", "R"), default="P")
    precio_coste = Column(DECIMAL(10, 2), default=0)
    concepto_auto = Column(String(100), nullable=True)
    producto = relationship("Producto")
    componente = relationship("ProductoProveedor")


class Fabricacion(Base):
    __tablename__ = "fabricacion"
    id_fabricacion = Column(Integer, primary_key=True, autoincrement=True)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    fecha = Column(Date, nullable=False)
    coste_total = Column(DECIMAL(12, 2), default=0)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    producto = relationship("Producto")
    usuario = relationship("Usuario")
    almacen = relationship("Almacen")
