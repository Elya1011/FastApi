import datetime
from pydantic import BaseModel, Field
from typing import Optional


class CreateAnimalRequest(BaseModel):
    animal_name: str = Field(
        min_length=1,
        max_length=50,
        examples=['lion', 'cat'],
        description='Название животного, максимум 50 символов'
    )
    description: str = Field(description='основные сведения, описание животного')


class CreateAnimalResponse(BaseModel):
    id: int
    animal_name: str
    description: str

    class Config:
        from_attributes = True


class UpdateAnimalRequest(BaseModel):
    animal_name: Optional[str] = Field(
        None,
        description='новое название животного'
    )
    description: Optional[str] = Field(
        None,
        description='новое описание животного'
    )


class UpdateAnimalResponse(CreateAnimalResponse):
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True
