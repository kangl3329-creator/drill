# app/api/v1/endpoints/games.py (公共接口版本)

import random
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.api import deps
from app.crud.crud_game import crud_game
from app.schemas.game import GameCreate, GameUpdate, GameInDB
from app.schemas.common import Response
from app.utils.custom_log import logger

router = APIRouter()


@router.get("/", response_model=Response[List[GameInDB]])
def read_games(
        db: Session = Depends(deps.get_db),
        skip: int = 0,
        limit: int = 100,
) -> Any:
    """
    (公共接口) 获取游戏记录列表。
    """
    games = crud_game.get_multi(db, skip=skip, limit=limit)
    return Response(data=games)


@router.get("/{game_id}", response_model=Response[GameInDB])
def read_game(
        *,
        db: Session = Depends(deps.get_db),
        game_id: int,
) -> Any:
    """
    (公共接口) 根据ID获取单个游戏记录。
    """
    game = crud_game.get(db, id=game_id)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game record not found")
    return Response(data=game)


@router.put("/{game_id}", response_model=Response[GameInDB])
def update_game(
        *,
        db: Session = Depends(deps.get_db),
        game_id: int,
        game_in: GameUpdate,
) -> Any:
    """
    (公共接口) 更新一个游戏记录。
    注意：此接口会更新所有传入的字段，包括昵称。
    如果只想更新部分字段并保持昵称不变，请使用 POST / 接口。
    """
    game = crud_game.get(db, id=game_id)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game record not found")

    updated_game = crud_game.update(db, db_obj=game, obj_in=game_in)
    logger.info(f"Public endpoint updated game record ID {game_id}.")
    return Response(data=updated_game)


@router.delete("/{game_id}", response_model=Response)
def delete_game(
        *,
        db: Session = Depends(deps.get_db),
        game_id: int,
) -> Any:
    """
    (公共接口) 删除一个游戏记录。
    """
    game = crud_game.get(db, id=game_id)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game record not found")

    crud_game.remove(db, id=game_id)
    logger.info(f"Public endpoint deleted game record ID {game_id}.")
    return Response(msg=f"Game record with ID {game_id} deleted successfully.")