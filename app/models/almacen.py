from sqlalchemy import Column, Integer, String, Enum, ForeignKey, TIMESTAMP, DECIMAL, Text, text
from sqlalchemy.orm import relationship
from app.database import Base


class Almacen(Base):
    __tablename__ = "almacen"
    id_almacen = Column(Integer, primary_key=True, autoincrement=True)
    id_direccion = Column(Integer, ForeignKey("direccion.id_direccion"), nullable=True)
    nombre = Column(String(150), nullable=False)
    tipo_almacen = Column(Enum("proveedor", "recepcion", "produccion"), nullable=False)
    capacidad = Column(Integer, default=0)
    direccion = relationship("Direccion")


class InventarioProveedor(Base):
    __tablename__ = "inventario_proveedor"
    id_producto_proveedor = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), primary_key=True)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), primary_key=True)
    stock_actual = Column(Integer, default=0)
    stock_maximo = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=0)
    ultima_actualizacion = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    producto_proveedor = relationship("ProductoProveedor")
    almacen = relationship("Almacen")


class InventarioProducto(Base):
    __tablename__ = "inventario_producto"
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), primary_key=True)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), primary_key=True)
    stock_actual = Column(Integer, default=0)
    stock_maximo = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=0)
    ultima_actualizacion = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    producto = relationship("Producto")
    almacen = relationship("Almacen")


class Transformacion(Base):
    __tablename__ = "transformacion"
    id_transformacion = Column(Integer, primary_key=True, autoincrement=True)
    id_producto_proveedor = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    id_almacen_origen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)
    id_almacen_destino = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    fecha = Column(String(10), nullable=False)
    estado = Column(Enum("pendiente", "en_proceso", "completada"), default="pendiente")
    notas = Column(Text)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    producto_proveedor = relationship("ProductoProveedor")
    producto = relationship("Producto")
    almacen_origen = relationship("Almacen", foreign_keys=[id_almacen_origen])
    almacen_destino = relationship("Almacen", foreign_keys=[id_almacen_destino])
