from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import models


def create(db: Session, sandwich):
    db_sandwich = models.Sandwich(
        sandwich_name=sandwich.sandwich_name,
        price=sandwich.price
    )
    try:
        db.add(db_sandwich)
        db.commit()
        db.refresh(db_sandwich)
    except Exception:
        # name is probably a duplicate
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not create sandwich")
    return db_sandwich


def read_all(db: Session):
    return db.query(models.Sandwich).all()


def read_one(db: Session, sandwich_id):
    return db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id).first()


def update(db: Session, sandwich_id, sandwich):
    db_sandwich = db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id)
    # only update the fields that were sent
    update_data = sandwich.model_dump(exclude_unset=True)
    try:
        db_sandwich.update(update_data, synchronize_session=False)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not update sandwich")
    return db_sandwich.first()


def delete(db: Session, sandwich_id):
    db_sandwich = db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id)
    try:
        db_sandwich.delete(synchronize_session=False)
        db.commit()
    except Exception:
        # still used by a recipe or order
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not delete sandwich")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
