from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Query, Response
from sqlalchemy import select
from schemes import CreateAnimalRequest, CreateAnimalResponse, UpdateAnimalRequest, UpdateAnimalResponse
from lifespan import lifespan
from dependency import SessionDependency
import crud, models


app = FastAPI(
    title='REST API',
    description='API для управления энциклопедией о животных',
    lifespan=lifespan
)


@app.post(
    '/encyclopedia',
    status_code=201,
    response_model=CreateAnimalResponse,
    summary='Create an animal entry',
    description='''
    ## Создание новой записи в энциклопедии животных
    
    Этот эндпоинт создаёт новую запись о животном в базе данных.
    
    ### Требования к данным:
    - **animal_name**: обязательное поле, от 1 до 50 символов
    - **description**: обязательное поле, любая непустая строка
    
    ### Пример использования:
    
     **Создание записи о льве:**
       ```json
       {
         'animal_name': 'Африканский лев',
         'description': 'Крупное хищное млекопитающее семейства кошачьих'
       }
       ```
    
    ### Возвращаемые данные:
    После успешного создания возвращается созданная запись с присвоенным ID
    и временными метками.
    
    ### Особенности:
    - Все поля обязательны
    - Автоматически проставляются даты создания и обновления
    ''',
    tags=['encyclopedia'],
    responses={
        201: {
            'description': 'Запись успешно создана',
            'content': {
                'application/json': {
                    'example': {
                        'id': 42,
                        'animal_name': 'Дельфин',
                        'description': 'Млекопитающее, обитающее в море, известно высоким интеллектом и общительностью',
                        'created_at': '2024-01-15T14:30:00Z',
                        'updated_at': '2024-01-15T14:30:00Z'
                    }
                }
            },
            'headers': {
            'Location': {
                'description': 'URL созданной записи',
                'schema': {'type': 'string'},
                'example': '/encyclopedia/42'
                }
            }
        },
        400: {
            'description': 'Неверный запрос (невалидные данные)',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['body', 'animal_name'],
                                'msg': 'field required',
                                'type': 'value_error.missing'
                            }
                        ]
                    }
                }
            }
        },
        422: {
            'description': 'Ошибка валидации данных',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['body', 'animal_name'],
                                'msg': 'ensure this value has at most 50 characters',
                                'type': 'value_error.any_str.max_length',
                                'ctx': {'limit_value': 50}
                            }
                        ]
                    }
                }
            }
        },
        500: {
            'description': 'Внутренняя ошибка сервера',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Не удалось создать запись в базе данных'
                    }
                }
            }
        }
    }
)
async def create_animal(animal: CreateAnimalRequest, session: SessionDependency):
    animal_dict = animal.model_dump(exclude_unset=True)
    animal_orm_obj = models.Encyclopedia(**animal_dict)
    await crud.add_item(session, animal_orm_obj)
    return animal_orm_obj


@app.patch(
    '/encyclopedia/{animal_id}',
    status_code=200,
    response_model=UpdateAnimalResponse,
    summary='edit information about animals ',
    description='''
    ## Частичное обновление записи о животном
    
    Этот эндпоинт позволяет обновить отдельные поля существующей записи о животном.
    В отличие от PUT, PATCH обновляет только переданные поля, оставляя остальные без изменений.
    
    ### Особенности PATCH-запросов:
    - **Частичное обновление**: можно обновить только одно поле или несколько
    - **Опциональные поля**: все поля в запросе необязательны
    - **Идемпотентность**: PATCH не всегда идемпотентен (в отличие от PUT)
    
    ### Примеры использования:
    
    **параметры:**
    - animal_name: str (1-50 символов) | None
    - description: str | None
    **Пример запроса:**
    ```json
    {
      'description': 'Млекопитающее, обитающее в море и очень умные'
    }
    ```
    
    ### Важно:
    - Если передать пустые значения для строковых полей, они будут сохранены как пустые строки
    - Чтобы не обновлять поле, просто не включайте его в запрос
    - Поле `updated_at` обновляется автоматически при любых изменениях
    ''',
    tags=['encyclopedia'],
    responses={
        200: {
            'description': 'Запись успешно обновлена',
            'content': {
                'application/json': {
                    'example': {
                        'id': 5,
                        'animal_name': 'Дельфин',
                        'description': 'Млекопитающее, обитающее в море и очень умные',
                        'created_at': '2024-01-10T14:30:00Z',
                        'updated_at': '2024-01-15T09:45:00Z'
                    }
                }
            }
        },
        400: {
            'description': 'Неверный запрос',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Нет данных для обновления'
                    }
                }
            }
        },
        404: {
            'description': 'Животное с указанным ID не найдено',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Животное с ID 999 не найдено'
                    }
                }
            }
        },
        422: {
            'description': 'Ошибка валидации данных',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['body', 'animal_name'],
                                'msg': 'ensure this value has at most 50 characters',
                                'type': 'value_error.any_str.max_length'
                            }
                        ]
                    }
                }
            }
        },
        500: {
            'description': 'Внутренняя ошибка сервера',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Не удалось обновить запись в базе данных'
                    }
                }
            }
        }
    }
)
async def update_animal(animal_id: int, data: UpdateAnimalRequest, session: SessionDependency):
    query = select(models.Encyclopedia).where(models.Encyclopedia.id == animal_id)
    animal_to_edit = await session.scalar(query)
    if not animal_to_edit:
        raise HTTPException(status_code=404, detail=f'Animal with ID {animal_id} not found')

    update_data = data.dict(exclude_unset=True)
    if update_data:
        for field, value in update_data.items():
            setattr(animal_to_edit, field, value)

        animal_to_edit.updated_at = datetime.utcnow()
        await crud.add_item(session, animal_to_edit)
    return animal_to_edit


@app.get(
    '/encyclopedia/all_animals',
    status_code=200,
    response_model=list[CreateAnimalResponse],
    summary='get all information in encyclopedia',
    tags=['encyclopedia'],
    description='''
    ## Получение списка животных с пагинацией, фильтрацией и сортировкой
    
    Этот эндпоинт позволяет получить список животных из энциклопедии с возможностью:
    - **Пагинации** (разбивка на страницы)
    - **Фильтрации** по названию животного
    - **Сортировки** по различным полям
    
    ### Примеры использования:
    
    1. **Базовый запрос (первые 10 животных):**
       ```
       GET /encyclopedia/all_animals
       ```
    
    2. **С фильтрацией по названию:**
       ```
       GET /encyclopedia/all_animals?animal_name=лев&limit=5
       ```
    
    3. **С пагинацией и сортировкой:**
       ```
       GET /encyclopedia/all_animals?limit=20&offset=40&sort_by=animal_name&order=asc
       ```
    
    ### Особенности:
    - Максимальное количество записей на странице: 100
    - По умолчанию сортировка по ID
    - Регистр не учитывается при фильтрации по названию
    ''',
    responses={
        200: {
            'description': 'Успешный запрос. Возвращает список животных.',
            'content': {
                'application/json': {
                    'example': [
                        {
                            'id': 1,
                            'animal_name': 'Африканский лев',
                            'description': 'Крупное хищное млекопитающее семейства кошачьих',
                            'created_at': '2024-01-15T10:30:00Z',
                            'updated_at': '2024-01-20T14:25:00Z'
                        },
                        {
                            'id': 2,
                            'animal_name': 'Амурский тигр',
                            'description': 'Самая крупная кошка в мире, обитает на Дальнем Востоке',
                            'created_at': '2024-01-16T11:45:00Z',
                            'updated_at': '2024-01-18T09:15:00Z'
                        }
                    ]
                }
            },
        },
        422: {
            'description': 'Ошибка валидации параметров запроса',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['query', 'limit'],
                                'msg': 'ensure this value is less than or equal to 100',
                                'type': 'value_error.number.not_le'
                            }
                        ]
                    }
                }
            }
        },
        500: {
            'description': 'Внутренняя ошибка сервера',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Произошла внутренняя ошибка сервера'
                    }
                }
            }
        }
    }
)
async def get_all_animals(
        session: SessionDependency,
        limit: int = Query(10, ge=1, le=100, description='кол-во записей на странице', examples=[10, 12]),
        offset: int = Query(0, ge=0, description='сколько записей пропустить', examples=[0, 10]),
        animal_name: Optional[str] = Query(
            None, description='фильтр по названию животного',
            examples=['lion', 'cat'],
            max_length=50
        ),
        sort_by: str = Query(
            'id',
            description='поле для сортировки: id, animal_name, created_at',
            examples=['animal_name', 'id'],
            pattern='^(id|animal_name|created_at)$'
        ),
        order: str = Query(
            'asc',
            description='порядок сортировки: asc (по возрастанию) или desc (по убыванию)',
            pattern='^(asc|desc)$'
        )
):
    query = select(models.Encyclopedia)
    if animal_name:
        query = query.where(models.Encyclopedia.animal_name.ilike(f'%{animal_name}%'))

    if sort_by == 'animal_name':
        sort_column = models.Encyclopedia.animal_name
    elif sort_by == 'created_at':
        sort_column = models.Encyclopedia.created_at
    else:
        sort_column = models.Encyclopedia.id

    if order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    query = query.offset(offset).limit(limit)
    result = await session.execute(query)
    animals = result.scalars().all()
    return animals


@app.get(
    '/encyclopedia/{animal_id}',
    status_code=200,
    response_model=UpdateAnimalResponse,
    summary='get information about animal by ID',
    description='''
    ## Получение детальной информации о животном
    
    Этот эндпоинт возвращает полную информацию о конкретном животном по его уникальному идентификатору.
    
    ### Использование:
    
    1. **Получение информации о животном с ID 5:**
       ```
       GET /encyclopedia/5
       ```
    
    2. **Получение информации о животном с ID 42:**
       ```
       GET /encyclopedia/42
       ```
    
    ### Что возвращается:
    - Полная информация о животном включая:
      - ID животного
      - Название животного
      - Подробное описание
      - Даты создания и обновления записи
    
    ### Особенности:
    - ID должен быть целым положительным числом
    - Если животное с указанным ID не найдено, вернётся ошибка 404
    ''',
    tags=['encyclopedia'],
    responses={
        200: {
            'description': 'Успешный запрос. Возвращает информацию о животном.',
            'content': {
                'application/json': {
                    'example': {
                        'id': 5,
                        'animal_name': 'Африканский слон',
                        'description': 'Крупнейшее наземное млекопитающее с хоботом и бивнями',
                        'created_at': '2024-01-10T14:30:00Z',
                        'updated_at': '2024-01-20T09:45:00Z'
                    }
                }
            }
        },
        404: {
            'description': 'Животное с указанным ID не найдено',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Животное с ID 999 не найдено'
                    }
                }
            }
        },
        422: {
            'description': 'Ошибка валидации параметра ID',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['path', 'animal_id'],
                                'msg': 'value is not a valid integer',
                                'type': 'type_error.integer'
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def get_animal(animal_id: int, session: SessionDependency):
    animal_orm_obj = await crud.get_item_by_id(session, models.Encyclopedia, animal_id)
    if not animal_orm_obj:
        raise HTTPException(status_code=404, detail=f'Животное с ID {animal_id} не найдено')
    return animal_orm_obj


@app.delete(
    '/encyclopedia/{animal_id}',
    status_code=204,
    summary='delete information about animal',
    description='''
    ## Удаление записи о животном из энциклопедии
    
    Этот эндпоинт полностью удаляет запись о животном по его ID.
    Удаление является необратимой операцией - после успешного выполнения
    запись невозможно восстановить через API.
    
    ### Особенности удаления:
    - **Полное удаление**: запись полностью удаляется из базы данных
    - **Необратимость**: нет корзины или возможности отмены через API
    - **Идемпотентность**: повторные DELETE к одному ID возвращают 404 или 204
    
    ### Пример использования:
    **параметры:**
    - animal_id: int
    **пример запроса:**
    ```json
    {
      'animal_id': 10
    }
    ```
    
    ### Важно:
    - После успешного удаления тело ответа отсутствует (204 No Content)
    - Если запись не найдена, возвращается 404 Not Found
    - ID должен быть целым положительным числом
    ''',
    tags=['encyclopedia'],
    responses={
        204: {
            'description': 'Запись успешно удалена. Тело ответа отсутствует.',
        },
        404: {
            'description': 'Животное с указанным ID не найдено',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Животное с ID 10 не найдено'
                    }
                }
            }
        },
        422: {
            'description': 'Ошибка валидации параметра ID',
            'content': {
                'application/json': {
                    'example': {
                        'detail': [
                            {
                                'loc': ['path', 'animal_id'],
                                'msg': 'value is not a valid integer',
                                'type': 'type_error.integer'
                            }
                        ]
                    }
                }
            }
        },
        500: {
            'description': 'Внутренняя ошибка сервера',
            'content': {
                'application/json': {
                    'example': {
                        'detail': 'Не удалось удалить запись из базы данных'
                    }
                }
            }
        }
    }
)
async def delete_animal(animal_id: int, session: SessionDependency):
    animal_orm_obj = await crud.get_item_by_id(session, models.Encyclopedia, animal_id)
    if not animal_orm_obj:
        raise HTTPException(status_code=404, detail='Animal not found')
    await crud.delete_item(session, animal_orm_obj)
    return Response(status_code=204)
