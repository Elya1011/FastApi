from typing import Type
from sqlalchemy import Integer, String, Text, DateTime, func
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
import config, datetime


engine = create_async_engine(config.PG_DSN)
Session = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase, AsyncAttrs):
    @property
    def id_dict(self):
        return {'id': self.id}


class Encyclopedia(Base):
    __tablename__ = "Encyclopedia"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    animal_name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    @property
    def dict(self):
        return {
            'id': self.id,
            'animal_name': self.animal_name,
            'description': self.description,
            'created_at': self.created_at
        }


ORM_OBJ = Encyclopedia
ORM_CLS = Type[Encyclopedia]


async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_orm():
    await engine.dispose()
