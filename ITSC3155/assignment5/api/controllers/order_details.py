from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status, Response
from ..models import models


def check_links(db: Session, order_id=None, sandwich_id=None):
    # the order and sandwich have to exist before we can add a detail line
    if order_id is not None and db.query(models.Order).filter(models.Order.id == order_id).first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if sandwich_id is not None and db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id).first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sandwich not found")


def create(db: Session, order_detail):
    check_links(db, order_detail.order_id, order_detail.sandwich_id)
    # one line on an order: which sandwich and how many
    db_detail = models.OrderDetail(
        order_id=order_detail.order_id,
        sandwich_id=order_detail.sandwich_id,
        amount=order_detail.amount
    )
    try:
        db.add(db_detail)
        db.commit()
        db.refresh(db_detail)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_detail


def read_all(db: Session):
    return db.query(models.OrderDetail).all()


def read_one(db: Session, order_detail_id):
    detail = db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id).first()
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order detail not found")
    return detail


def update(db: Session, order_detail_id, order_detail):
    db_detail = db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id)
    if db_detail.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order detail not found")
    update_data = order_detail.model_dump(exclude_unset=True)
    check_links(db, update_data.get("order_id"), update_data.get("sandwich_id"))
    try:
        db_detail.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_detail.first()


def delete(db: Session, order_detail_id):
    db_detail = db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id)
    if db_detail.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order detail not found")
    try:
        db_detail.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
