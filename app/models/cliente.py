from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import relationship
from app.database import Base


class Provincia(Base):
    __tablename__ = "provincia"
    id_provincia = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False, unique=True)


class Direccion(Base):
    __tablename__ = "direccion"
    id_direccion = Column(Integer, primary_key=True, autoincrement=True)
    id_provincia = Column(Integer, ForeignKey("provincia.id_provincia"), nullable=False)
    calle = Column(String(200), nullable=False)
    numero = Column(String(20))
    codigo_postal = Column(String(10), nullable=False)
    ciudad = Column(String(100), nullable=False)
    provincia = relationship("Provincia")


class Cliente(Base):
    __tablename__ = "cliente"
    id_cliente = Column(Integer, primary_key=True, autoincrement=True)
    id_direccion = Column(Integer, ForeignKey("direccion.id_direccion"), nullable=True)
    nombre = Column(String(150), nullable=False)
    telefono = Column(String(20))
    email = Column(String(150))
    estado = Column(Enum("activo", "inactivo"), default="activo")
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    direccion = relationship("Direccion")
