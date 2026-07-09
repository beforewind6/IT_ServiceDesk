"""
初始化脚本：构建Chroma向量数据库
首次运行前执行: python setup_data.py
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Tools.VecStore import VecStore


def main():
    vec = VecStore()
    print("正在读取 data/ 目录下的知识文档...")
    db = vec.get_db()
    print(f"向量库已构建，存储路径: {vec.chroma_dir}")
    print("初始化完成！现在可以启动服务了：")
    print("  python app_api.py          # 启动FastAPI后端")
    print("  streamlit run app_streamlit.py  # 启动Streamlit前端")


if __name__ == "__main__":
    main()
