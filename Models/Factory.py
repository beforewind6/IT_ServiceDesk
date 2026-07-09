import os
import sys
import openai
from langchain_openai import ChatOpenAI
from langchain_core.embeddings import Embeddings
from Utils.FileReader import ConfigHandler

sys.path.append(os.path.dirname(os.getcwd()))

config_reader = ConfigHandler()
model_conf = config_reader.read_yaml(os.path.join(os.getcwd(), "Configs/config.yml"))

# API Key: 优先读环境变量，其次读配置文件
API_KEY = os.getenv("IT_API_KEY") or model_conf.get("api_key", "")
BASE_URL = os.getenv("IT_BASE_URL") or model_conf.get("base_url", "")

if API_KEY in ("", "your-api-key-here"):
    print("=" * 60)
    print(" 请先配置 API Key！以下两种方式任选其一：")
    print("  1) 设置环境变量: export IT_API_KEY=sk-your-key")
    print("  2) 修改配置文件: Configs/config.yml 中的 api_key")
    print("=" * 60)
    API_KEY = "sk-placeholder"


class ChatModelFactory:
    def __init__(self):
        pass

    def get_model(self):
        return ChatOpenAI(
            model=model_conf.get("model_name", "qwen-plus"),
            api_key=API_KEY,
            base_url=BASE_URL,
        )


class CustomEmbeddings(Embeddings):
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.client = openai.OpenAI(api_key=api_key, base_url=base_url)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        result = []
        batch_size = 10
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            r = self.client.embeddings.create(model=self.model, input=batch)
            result.extend([d.embedding for d in r.data])
        return result

    def embed_query(self, text: str) -> list[float]:
        r = self.client.embeddings.create(model=self.model, input=text)
        return r.data[0].embedding


class EmbeddingModelFactory:
    def __init__(self):
        pass

    def get_model(self):
        return CustomEmbeddings(
            model=model_conf.get("embedding_name", "text-embedding-v3"),
            api_key=API_KEY,
            base_url=BASE_URL,
        )


llm = ChatModelFactory().get_model()
embed_model = EmbeddingModelFactory().get_model()
