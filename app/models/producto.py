from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, DECIMAL, Text, text
from sqlalchemy.orm import relationship
from app.database import Base


class ProductoProveedor(Base):
    __tablename__ = "producto_proveedor"
    id_producto_proveedor = Column(Integer, primary_key=True, autoincrement=True)
    id_proveedor = Column(Integer, ForeignKey("proveedor.id_proveedor"), nullable=False)
    nombre = Column(String(200), nullable=False)
    tipo_prenda = Column(Enum("manga_corta", "manga_larga", "tirantes", "sudadera"), nullable=False)
    talla = Column(String(10), nullable=False)
    color = Column(String(50))
    precio_compra = Column(DECIMAL(10, 2), nullable=False)
    descripcion = Column(Text)
    estado = Column(Enum("activo", "inactivo"), default="activo")
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    proveedor = relationship("Proveedor")


class Producto(Base):
    __tablename__ = "producto"
    id_producto = Column(Integer, primary_key=True, autoincrement=True)
    id_producto_proveedor = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), nullable=False)
    nombre = Column(String(200), nullable=False)
    tipo_prenda = Column(Enum("manga_corta", "manga_larga", "tirantes", "sudadera"), nullable=False)
    talla = Column(String(10), nullable=False)
    color = Column(String(50))
    precio_venta = Column(DECIMAL(10, 2), nullable=False)
    descripcion = Column(Text)
    estado = Column(Enum("activo", "inactivo"), default="activo")
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    producto_proveedor = relationship("ProductoProveedor")
    tipo_producto = Column(Enum("simple", "compuesto"), nullable=False, default="simple")
