from sqlalchemy import Column, Integer, String, DECIMAL, Date, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import relationship
from app.database import Base


class FacturaCompra(Base):
    __tablename__ = "factura_compra"
    id_factura_compra = Column(Integer, primary_key=True, autoincrement=True)
    numero_factura_proveedor = Column(String(100), nullable=False)
    id_proveedor = Column(Integer, ForeignKey("proveedor.id_proveedor"), nullable=False)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)
    fecha_factura = Column(Date, nullable=False)
    total = Column(DECIMAL(12, 2), default=0)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    proveedor = relationship("Proveedor")
    almacen = relationship("Almacen")
    lineas = relationship("LineaFacturaCompra", back_populates="factura", cascade="all, delete-orphan")


class LineaFacturaCompra(Base):
    __tablename__ = "linea_factura_compra"
    id_linea = Column(Integer, primary_key=True, autoincrement=True)
    id_factura_compra = Column(Integer, ForeignKey("factura_compra.id_factura_compra", ondelete="CASCADE"), nullable=False)
    numero_linea = Column(Integer, nullable=False)
    id_producto_proveedor = Column(Integer, ForeignKey("producto_proveedor.id_producto_proveedor"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_compra = Column(DECIMAL(10, 2), nullable=False)
    importe = Column(DECIMAL(12, 2), nullable=False)
    factura = relationship("FacturaCompra", back_populates="lineas")
    producto_proveedor = relationship("ProductoProveedor")


class FacturaVenta(Base):
    __tablename__ = "factura_venta"
    id_factura_venta = Column(Integer, primary_key=True, autoincrement=True)
    id_cliente = Column(Integer, ForeignKey("cliente.id_cliente"), nullable=False)
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)
    fecha_factura = Column(Date, nullable=False)
    total = Column(DECIMAL(12, 2), default=0)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    cliente = relationship("Cliente")
    almacen = relationship("Almacen")
    lineas = relationship("LineaFacturaVenta", back_populates="factura", cascade="all, delete-orphan")


class LineaFacturaVenta(Base):
    __tablename__ = "linea_factura_venta"
    id_linea = Column(Integer, primary_key=True, autoincrement=True)
    id_factura_venta = Column(Integer, ForeignKey("factura_venta.id_factura_venta", ondelete="CASCADE"), nullable=False)
    numero_linea = Column(Integer, nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_venta = Column(DECIMAL(10, 2), nullable=False)
    importe = Column(DECIMAL(12, 2), nullable=False)
    factura = relationship("FacturaVenta", back_populates="lineas")
    producto = relationship("Producto")
