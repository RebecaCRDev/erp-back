from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import relationship
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(150), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    rol = Column(Enum("admin", "usuario"), default="usuario")
    estado = Column(Enum("activo", "inactivo"), default="activo")
    ultimo_login = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    permisos = relationship("PermisoUsuario", back_populates="usuario", cascade="all, delete-orphan")


class PermisoUsuario(Base):
    __tablename__ = "permiso_usuario"

    id_permiso = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario", ondelete="CASCADE"), nullable=False)
    modulo = Column(Enum(
        "dashboard", "clientes", "proveedores", "productos",
        "productos_proveedor", "pedidos_cliente", "pedidos_proveedor",
        "inventario", "envios", "pagos", "almacenes", "usuarios"
    ), nullable=False)
    nivel = Column(Enum("ninguno", "ver", "ver_editar"), default="ninguno")

    usuario = relationship("Usuario", back_populates="permisos")
