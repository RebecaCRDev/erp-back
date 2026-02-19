from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import LoginRequest, Token, UsuarioMe
from app.utils.security import verify_password, create_access_token, get_current_user, hash_password

router = APIRouter(prefix="/api/auth", tags=["Autenticacion"])


@router.post("/login", response_model=Token)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(Usuario.email == request.email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contrasena incorrectos"
        )

    if user.password_hash.startswith("TEMP_HASH_"):
        temp_password = user.password_hash.replace("TEMP_HASH_", "")
        if request.password != temp_password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email o contrasena incorrectos"
            )
        user.password_hash = hash_password(temp_password)
        db.commit()
    else:
        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email o contrasena incorrectos"
            )

    if user.estado == "inactivo":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario desactivado. Contacte al administrador."
        )

    user.ultimo_login = datetime.now(timezone.utc)
    db.commit()

    access_token = create_access_token(data={"sub": user.id_usuario, "rol": user.rol})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UsuarioMe)
def get_me(current_user: Usuario = Depends(get_current_user)):
    return current_user
