from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status, Response
from ..models import models


def create(db: Session, resource):
    # make a new resource (ingredient) row
    db_resource = models.Resource(
        item=resource.item,
        amount=resource.amount
    )
    try:
        db.add(db_resource)
        db.commit()
        db.refresh(db_resource)
    except SQLAlchemyError as e:
        # item names are unique so a duplicate ends up here
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_resource


def read_all(db: Session):
    return db.query(models.Resource).all()


def read_one(db: Session, resource_id):
    resource = db.query(models.Resource).filter(models.Resource.id == resource_id).first()
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    return resource


def update(db: Session, resource_id, resource):
    db_resource = db.query(models.Resource).filter(models.Resource.id == resource_id)
    if db_resource.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    update_data = resource.model_dump(exclude_unset=True)
    try:
        db_resource.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_resource.first()


def delete(db: Session, resource_id):
    db_resource = db.query(models.Resource).filter(models.Resource.id == resource_id)
    if db_resource.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    try:
        db_resource.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        # cant delete it if a recipe still uses it
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
