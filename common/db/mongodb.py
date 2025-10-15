from pymongo import MongoClient
import threading

db_config = {'uri': 'mongodb://localhost:27017', 'db_name': "", 'maxPoolSize': 10}
class MongoDBClient(object):
    _instance = None
    _lock = threading.Lock()
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(MongoDBClient, cls).__new__(cls)
                    cls._instance._init()
        return cls._instance

    def _init(self):
        self._client = MongoClient(db_config['uri'], maxPoolSize=db_config['maxPoolSize'])
        self.db = self._client[db_config['db_name']]

    def get_database(self):
        return self.db

    def get_collection(self, collection_name):
        return self.db[collection_name]

# 提供一个全局方法获取数据库
def get_db():
    mongo = MongoDBClient()
    return mongo.get_database()