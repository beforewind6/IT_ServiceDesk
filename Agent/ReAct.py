import os
import re
from typing import List, Optional, Tuple

from langchain_community.chat_message_histories.in_memory import ChatMessageHistory
from langchain_core.language_models.chat_models import BaseChatModel
from langchain.output_parsers import PydanticOutputParser, OutputFixingParser
from langchain.schema.output_parser import StrOutputParser
from langchain.tools.base import BaseTool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import render_text_description
from pydantic import ValidationError

from Agent.Action import Action


class ReActAgent:
    @staticmethod
    def extract_json(text: str) -> str | None:
        pattern = re.compile(r'```json(.*?)```', flags=re.DOTALL)
        matches = pattern.findall(text)
        return matches[-1] if matches else None

    @staticmethod
    def format_observations(response: str, action: Action, observation: str) -> str:
        rst = re.sub(r"```json(.*?)```", "", response, flags=re.DOTALL)
        rst += "\n" + str(action) + "\n返回结果为：\n" + observation
        return rst

    def __init__(self, llm: BaseChatModel, tools: List[BaseTool], main_prompt_file_path: str):
        self.llm = llm
        self.tools = tools
        self.output_parser = PydanticOutputParser(pydantic_object=Action)
        try:
            self.robust_parser = OutputFixingParser.from_llm(parser=self.output_parser, llm=llm)
        except Exception as e:
            print(f"Output parser init warning: {e}")
        self.main_prompt_file_path = main_prompt_file_path
        self.__init_prompts()
        self.__init_chains()

    def __init_prompts(self):
        with open(os.path.join(os.getcwd(), self.main_prompt_file_path), 'r', encoding='utf-8') as f:
            self.prompt = ChatPromptTemplate.from_messages([
                MessagesPlaceholder(variable_name="chat_history"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]) + ChatPromptTemplate.from_messages([
                ("human", f.read()),
            ]).partial(
                tools=render_text_description(self.tools),
                tool_names=",".join([t.name for t in self.tools]),
                format_instructions=self.output_parser.get_format_instructions(),
            )

    def __init_chains(self):
        self.main_chains = (self.prompt | self.llm | StrOutputParser())

    def confirm_tool(self, tool_name: str) -> Optional[BaseTool]:
        for tool in self.tools:
            if tool.name == tool_name:
                return tool
        return None

    def step_by_step(self, task, short_term_memory=None, chat_history=None, verbose=False) -> Tuple[Action, str]:
        inputs = {
            "input": task,
            "agent_scratchpad": short_term_memory or [],
            "chat_history": chat_history.messages if chat_history else [],
        }
        response = ""
        for s in self.main_chains.stream(inputs):
            response += s
        json_action = self.extract_json(response)
        action = self.robust_parser.parse(json_action if isinstance(json_action, dict) else response)
        return action, response

    def exec_actions(self, action: Action) -> str:
        tool = self.confirm_tool(action.tool_name)
        if tool is None:
            return f"Error: 未找到工具 '{action.tool_name}'，请从可用工具列表中选择。"
        try:
            observation = tool.run(action.args)
            return observation
        except ValidationError as e:
            return f"参数错误: {e}, args: {action.args}"
        except Exception as e:
            return f"执行错误: {str(e)}, args: {action.args}"

    def execute(self, task: str, uuid: int, chat_history: ChatMessageHistory, verbose=False) -> str:
        short_term_memory = []
        action, response = self.step_by_step(
            task=task, short_term_memory=short_term_memory,
            chat_history=chat_history, verbose=verbose
        )
        answer = self.exec_actions(action)
        short_term_memory.append(self.format_observations(response, action, answer))
        chat_history.add_user_message(task)
        chat_history.add_ai_message(answer)
        return answer
