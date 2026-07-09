import yaml
import pandas as pd


class FileReader:
    def __init__(self):
        pass

    def read_txt(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def read_csv(self, file_path):
        return pd.read_csv(file_path)


class ConfigHandler:
    def __init__(self):
        pass

    def read_yaml(self, file_path, encoding='utf-8'):
        with open(file_path, 'r', encoding=encoding) as f:
            return yaml.load(f.read(), Loader=yaml.FullLoader)
