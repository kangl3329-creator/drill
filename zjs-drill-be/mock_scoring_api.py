# mock_scoring_api.py (修正版)
import uvicorn
from fastapi import FastAPI, Body, Request
from pydantic import BaseModel
from typing import List
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - MOCK_API - %(message)s')


class CommentPayload(BaseModel):
    id: int
    comment: str
    game_id: int
    parent_id: int
    task_id: int
    camp: str
    create_at: str


class ScoreResult(BaseModel):
    type: str
    lable: str
    score: int
    comment_id: int


class CommentResult(BaseModel):
    effective: int  # 1. 有效  0. 无效
    scores: List[ScoreResult]  # ✨ 修正：这里应该是 ScoreResult 的列表


app = FastAPI()


# ✨ 修正：response_model 应该匹配实际返回的 CommentResult 对象
@app.post("/ai_model/score_comment", response_model=CommentResult)
async def score_comment_endpoint(request: Request, comment: CommentPayload = Body(...)):
    client_host = request.client.host
    logging.info(f"Received scoring request from client: {client_host}")
    logging.info(f"Payload: {comment.model_dump_json()}")

    scores = [
        ScoreResult(type="quantity", lable="内容与质量", score=80, comment_id=comment.id),
        ScoreResult(type="specific", lable="事实追问", score=10, comment_id=comment.id),
        ScoreResult(type="strategy", lable="质疑反制", score=20, comment_id=comment.id),
        ScoreResult(type="team", lable="加固", score=30, comment_id=comment.id)
    ]

    # 假设所有评论都有效
    result = CommentResult(effective=1, scores=scores)

    logging.info(f"Returning result: {result.model_dump_json()}")
    return result


@app.get("/")
def read_root():
    return {"status": "Mock Scoring API is running and healthy"}


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=9000)