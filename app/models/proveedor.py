from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import relationship
from app.database import Base


class Proveedor(Base):
    __tablename__ = "proveedor"
    id_proveedor = Column(Integer, primary_key=True, autoincrement=True)
    id_direccion = Column(Integer, ForeignKey("direccion.id_direccion"), nullable=True)
    nombre = Column(String(150), nullable=False)
    telefono = Column(String(20))
    email = Column(String(150))
    estado = Column(Enum("activo", "inactivo"), default="activo")
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    direccion = relationship("Direccion")
