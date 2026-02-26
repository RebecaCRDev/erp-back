from sqlalchemy import Column, Integer, String, DECIMAL, Enum
from app.database import Base


class ConfigCostesPrenda(Base):
    __tablename__ = "config_costes_prenda"
    id_config = Column(Integer, primary_key=True, autoincrement=True)
    tipo_prenda = Column(Enum("manga_corta", "manga_larga", "tirantes", "sudadera"), nullable=False)
    concepto = Column(String(100), nullable=False)
    tipo_componente = Column(Enum("P", "S", "R"), default="S")
    cantidad = Column(DECIMAL(10, 3), default=1)
    precio_coste = Column(DECIMAL(10, 2), nullable=False)
