from fastapi import Depends, APIRouter, Form, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from werkzeug.security import generate_password_hash
from sqlalchemy import select
from models.models import User
from schemas.user import UserOut
from settings import get_db
from tools.auth import authenticate_user, create_access_token, credentials_exception
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import RedirectResponse

router = APIRouter()


@router.post("/token")
async def generate_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await authenticate_user(form_data.username, form_data.password)
    if not user:
        raise credentials_exception

    data_payload = {"sub": str(user.id), "email": user.email, "is_admin": user.is_admin}
    access_token = create_access_token(payload=data_payload)

    # Переконайтеся, що повертаєте правильний формат
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username
    }



@router.post("/register")
async def create_user(
        username: str = Form(...),
        email: str = Form(...),
        password: str = Form(...),
        db: AsyncSession = Depends(get_db)
):
    existing_user = await db.execute(select(User).where(User.username == username))
    if existing_user.scalar_one_or_none():

        return RedirectResponse(url="/auth/register?error=Користувач+з+таким+логіном+вже+існує", status_code=303)


    existing_email = await db.execute(select(User).where(User.email == email))
    if existing_email.scalar_one_or_none():
        return RedirectResponse(url="/auth/register?error=Користувач+з+таким+email+вже+існує", status_code=303)


    hashed_password = generate_password_hash(password)


    new_user = User(
        username=username,
        email=email,
        password=hashed_password
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return RedirectResponse(url="/auth/login?message=Реєстрація+успішна!", status_code=303)


@router.post("/login")
async def login_user(
        response: Response,
        username: str = Form(...),
        password: str = Form(...),
):
    user = await authenticate_user(username, password)
    if not user:
        return RedirectResponse(url="/auth/login?error=Невірний+логін+або+пароль", status_code=303)

    data_payload = {"sub": str(user.id), "email": user.email, "is_admin": user.is_admin}
    access_token = create_access_token(payload=data_payload)


    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=300,
        path="/"
    )

    # Перенаправляємо на головну сторінку
    return RedirectResponse(url="/", status_code=303)