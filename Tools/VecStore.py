import os
import sys

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

sys.path.append(os.path.dirname(os.getcwd()))
from Utils.FileReader import FileReader, ConfigHandler
from Models.Factory import embed_model

reader = FileReader()
config_reader = ConfigHandler()
config_yaml = config_reader.read_yaml(os.path.join(os.getcwd(), "Configs/rag_config.yml"))


class VecStore:
    def __init__(self, data_dir=None, chroma_dir=None):
        self.data_dir = data_dir or config_yaml["DATA_PATH"]
        self.chroma_dir = chroma_dir or config_yaml["CHROMA_PATH"]

    def get_db(self):
        documents = self.load_documents()
        chunks = self.split_text(documents)
        db = Chroma.from_documents(
            documents=chunks,
            embedding=embed_model,
            persist_directory=self.chroma_dir,
        )
        return db

    def load_documents(self):
        from langchain.schema import Document
        docs = []
        if not os.path.exists(self.data_dir):
            return docs
        for file in os.listdir(self.data_dir):
            file_path = os.path.join(self.data_dir, file)
            if file.endswith('.txt') or file.endswith('.md'):
                content = reader.read_txt(file_path)
                if content:
                    docs.append(Document(page_content=content, metadata={"source": file}))
        return docs

    def split_text(self, documents):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=100,
            length_function=len,
            add_start_index=True,
        )
        chunks = text_splitter.split_documents(documents)
        print(f"Split {len(documents)} documents into {len(chunks)} chunks.")
        return chunks

    def load_chroma(self):
        return Chroma(persist_directory=self.chroma_dir, embedding_function=embed_model)
