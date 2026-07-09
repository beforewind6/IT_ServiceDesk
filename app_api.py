import re
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager

from Agent.ReAct import ReActAgent
from Models.Factory import ChatModelFactory
from Tools.Tools import rag_qa_tool, ticket_tool
from langchain_community.chat_message_histories.in_memory import ChatMessageHistory


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("IT Service Desk API started.")
    yield
    print("IT Service Desk API shutting down.")

app = FastAPI(title="IT智能服务台 API", version="1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    query: str = Field(..., description="用户问题")
    uuid: int = Field(default=1001, description="会话标识")


class QueryResponse(BaseModel):
    answer: str = Field(..., description="系统回答")


def launch_agent(query: str, agent: ReActAgent, uuid: int = 1001) -> str:
    chat_history = ChatMessageHistory()
    reply = agent.execute(query, uuid, chat_history=chat_history, verbose=True)
    return reply


@app.get("/", response_model=dict)
def root():
    return {"status": "ok", "service": "IT智能服务台", "version": "1.0"}


@app.post("/predict", response_model=QueryResponse)
def predict(req: QueryRequest):
    try:
        if not req.query.strip():
            raise HTTPException(status_code=400, detail="请输入问题描述")

        llm = ChatModelFactory().get_model()
        tools = [rag_qa_tool, ticket_tool]

        agent = ReActAgent(
            llm=llm,
            tools=tools,
            main_prompt_file_path="prompts/main.txt",
        )

        response = launch_agent(req.query, agent, req.uuid)

        if '<think>' in response and '</think>\n\n答：' in response:
            answer = re.sub(r'<think>.*?</think>\n\n答：', '', response, flags=re.DOTALL).strip()
        elif '<think>' in response and '</think>' in response:
            answer = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL).strip()
        else:
            answer = response.strip()

        return QueryResponse(answer=answer)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app_api:app", host="0.0.0.0", port=8002, reload=True)
