from database import Base
from sqlalchemy import Column, Integer, String, Float


class SmartHomeModel(Base):
    __tablename__ = "Plans"
    plan_id = Column(Integer, primary_key=True, index=True)
    plan_code = Column(String(50), unique=True, nullable=False)
    plan_name = Column(String(255), nullable=False)
    device_quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)


