import warnings
warnings.filterwarnings("ignore")

from langchain.tools import StructuredTool
from .RagQATool import rag_qa
from .TicketTool import generate_ticket

rag_qa_tool = StructuredTool.from_function(
    func=rag_qa,
    name="IT知识库检索",
    description="检索企业IT知识库，回答关于IT政策、软件使用、网络安全、系统故障等问题。参数: {'query': '用户问题'}",
)

ticket_tool = StructuredTool.from_function(
    func=generate_ticket,
    name="生成IT工单",
    description="根据用户描述的IT问题或需求，生成规范的IT服务工单或处理报告。参数: {'query': '问题描述'}",
)
