from fastapi import FastAPI, HTTPException, status, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from database import get_db
from services import create_plan_ser, get_plan_ser, get_plan_by_id_ser

from sqlalchemy import text
from sqlalchemy.orm import Session
from database import Base, engine

Base.metadata.create_all(bind=engine)


app = FastAPI()

class PlanCreate(BaseModel):
    plan_code: str
    plan_name: str
    device_quantity: int = Field(gt = 0)
    price: float = Field(gt=0)

def to_dict(plan):
    return {
        "plan_id": plan.plan_id,
        "plan_code": plan.plan_code,
        "plan_name": plan.plan_name,
        "device_quantity": plan.device_quantity,
        "price": plan.price
    }

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path: str

def success_response(status_code: int, message: str, data: Any, error: str, path: str):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data = data,
        error = error,
        timestamp=datetime.now().isoformat(),
        path=path
    )

def exception_handler(status_code: int, message: str, data: Any = None, error: str = None, path: str = None):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path
        }
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return exception_handler(
        status_code=exc.status_code,
        message=exc.detail,
        data=None,
        error="Failed!",
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    return exception_handler(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Failed!",
        data=None,
        error=str(exc),
        path=request.url.path
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handlers(request: Request, exc: RequestValidationError):
    return exception_handler(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            message="Failed!",
            data=None,
            error=exc.errors(),
            path=request.url.path
        )

@app.get("/connect")
def check_connect(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "message": "Connected Successful!"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.post("/smart-home-plans")
def create_plan(request: Request, plan: PlanCreate, db: Session = Depends(get_db)):
    result = create_plan_ser(
        db=db,
        plan_code=plan.plan_code,
        plan_name=plan.plan_name,
        device_quantity=plan.device_quantity,
        price=plan.price
    )

    return success_response(
        status_code=status.HTTP_201_CREATED,
        message="Created Success!",
        data = to_dict(result),
        error=None,
        path=request.url.path
    )

@app.get("/smart-home-plans")
def get_plans(request: Request,db: Session = Depends(get_db)):
    result = get_plan_ser(
        db=db,
    )

    return success_response(
        status_code=status.HTTP_200_OK,
        message="Successful!",
        data = (to_dict(i) for i in result),
        error=None,
        path=request.url.path
    )

@app.get("/smart-home-plans/{plan_id}")
def get_plan_by_id(request: Request, plan_id: int, db: Session = Depends(get_db)):
    result = get_plan_by_id_ser(db = db, plan_id=plan_id)

    return success_response(
        status_code=status.HTTP_201_CREATED,
        message="Successful!",
        data = to_dict(result),
        error=None,
        path=request.url.path
    )