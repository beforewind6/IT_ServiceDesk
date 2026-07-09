import os
from Models.Factory import ChatModelFactory


def generate_ticket(query: str) -> str:
    """根据用户描述生成IT工单或服务报告"""
    prompt_path = os.path.join(os.getcwd(), "prompts/ticket_prompt.txt")
    with open(prompt_path, 'r', encoding='utf-8') as f:
        template = f.read()

    llm = ChatModelFactory().get_model()
    prompt = template.format(query=query)
    result = llm.invoke(prompt)
    return result.content
