from fastapi import Depends, APIRouter, Query, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from werkzeug.security import generate_password_hash

from models.models import User, RepairRequest
from settings import get_db, async_session
from tools.auth import get_current_user


router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/", include_in_schema=False)
async def index(
    request: Request,
    # current_user: User = Depends(get_current_user),
    error: str | None = None,
):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            #  "current_user": current_user,
            "error": error,
        },
    )


@router.get("/auth/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/auth/register")
async def register_page(request: Request):
    error = request.query_params.get("error")
    return templates.TemplateResponse("register.html", {"request": request, "error": error})

@router.get("/auth/login")
async def login_page(request: Request):
    message = request.query_params.get("message")
    error = request.query_params.get("error")
    return templates.TemplateResponse("login.html", {"request": request, "message": message, "error": error})


@router.get("/requests/new")
async def new_request_page(request: Request):
    return templates.TemplateResponse("new_request.html", {"request": request})

@router.get("/requests")
async def my_requests_page(request: Request, current_user: User = Depends(get_current_user)):
    # Тут буде логіка отримання заявок користувача
    return templates.TemplateResponse("my_requests.html", {
        "request": request,
        "requests": []  # Тут будуть реальні дані
    })

@router.get("/requests/{request_id}")
async def request_detail_page(request: Request, request_id: int):
    # Тут буде логіка отримання деталей заявки
    return templates.TemplateResponse("request_detail.html", {
        "request": request,
        "request": {}  # Тут будуть реальні дані
    })


@router.get("/requests")
async def my_requests_page(request: Request):
    return templates.TemplateResponse("my_requests.html", {"request": request})


@router.get("/my-requests")
async def my_requests_page(
        request: Request,
        current_user: User = Depends(get_current_user)
):
    async with async_session() as session:
        stmt = select(RepairRequest).where(RepairRequest.user_id == current_user.id)
        result = await session.execute(stmt)
        requests = result.scalars().all()

    return templates.TemplateResponse("my_requests.html", {
        "request": request,
        "requests": requests,
        "current_user": current_user
    })


@router.get("/my-simple-requests")
async def my_simple_requests_page(
        request: Request,
        current_user: User = Depends(get_current_user)
):
    async with async_session() as session:
        stmt = select(RepairRequest).where(RepairRequest.user_id == current_user.id)
        result = await session.execute(stmt)
        requests = result.scalars().all()

    return templates.TemplateResponse("my_simple_requests.html", {
        "request": request,
        "requests": requests,
        "current_user": current_user
    })