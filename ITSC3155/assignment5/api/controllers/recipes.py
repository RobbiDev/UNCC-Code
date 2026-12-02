from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status, Response
from ..models import models


def check_links(db: Session, sandwich_id=None, resource_id=None):
    # make sure the sandwich and resource actually exist before linking them
    if sandwich_id is not None and db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id).first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sandwich not found")
    if resource_id is not None and db.query(models.Resource).filter(models.Resource.id == resource_id).first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")


def create(db: Session, recipe):
    check_links(db, recipe.sandwich_id, recipe.resource_id)
    # a recipe says how much of one resource a sandwich needs
    db_recipe = models.Recipe(
        sandwich_id=recipe.sandwich_id,
        resource_id=recipe.resource_id,
        amount=recipe.amount
    )
    try:
        db.add(db_recipe)
        db.commit()
        db.refresh(db_recipe)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_recipe


def read_all(db: Session):
    return db.query(models.Recipe).all()


def read_one(db: Session, recipe_id):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return recipe


def update(db: Session, recipe_id, recipe):
    db_recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id)
    if db_recipe.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    update_data = recipe.model_dump(exclude_unset=True)
    # if they're changing the sandwich or resource, check those exist too
    check_links(db, update_data.get("sandwich_id"), update_data.get("resource_id"))
    try:
        db_recipe.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return db_recipe.first()


def delete(db: Session, recipe_id):
    db_recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id)
    if db_recipe.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    try:
        db_recipe.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e.__dict__.get("orig", e)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
