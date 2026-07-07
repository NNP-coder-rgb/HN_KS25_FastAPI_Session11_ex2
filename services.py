from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from model import SmartHomeModel


def create_plan_ser(db: Session, plan_code: str, plan_name: str, device_quantity: int, price: float):
    plan = db.query(SmartHomeModel).filter(SmartHomeModel.plan_code == plan_code).first()
    if plan:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bad Request"
        )
    new_plan = SmartHomeModel(
        plan_code = plan_code,
        plan_name = plan_name,
        device_quantity = device_quantity,
        price = price
    )

    try:
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)

        return new_plan
    except Exception as e:
        db.rollback()
        raise HTTPException (
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

def get_plan_ser(db: Session):
    plans = db.query(SmartHomeModel).all()

    if not plans:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sach thiet bi rong"
        )
    return plans

def get_plan_by_id_ser(db: Session, plan_id: int):
    plan = db.query(SmartHomeModel).filter(SmartHomeModel.plan_id == plan_id).first()

    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong Tim Thay Goi Thiet Bi"
        )

    return plan