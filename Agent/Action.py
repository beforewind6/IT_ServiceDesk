from pydantic import BaseModel, Field


class Action(BaseModel):
    tool_name: str = Field(description="工具或指令名称")
    args: dict = Field(description="工具或指令参数，格式为 {'arg_name': 'arg_value'}")
