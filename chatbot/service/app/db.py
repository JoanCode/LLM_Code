from typing import List
from bson import ObjectId
from pymongo import MongoClient
import threading
from .config import config


# MONGODB class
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

    # 数据库初始化
    def _init(self):
        self._client = MongoClient(config.MONGODB_URI, maxPoolSize=config.MONGODB_MAX_POOL_SIZE)
        self.db = self._client[config.MONGODB_DB_NAME]

    # 获取集合
    def get_collection(self, collection_name):
        return self.db[collection_name]

    # 内部函数 CRUD操作
    def insert_one(self, collection_name, data):
        return self.get_collection(collection_name).insert_one(data)

    def update_one(self, collection_name, field, value):
        return self.get_collection(collection_name).update_one(field, value)

    def delete_one(self, collection_name, data):
        return self.get_collection(collection_name).delete_one(data)

    def insert_many(self, collection_name, data):
        return self.get_collection(collection_name).insert_many(data)

    def delete_collection(self, collection_name):
        return self.get_collection(collection_name)

    def get_one(self, collection_name, field):
        return self.get_collection(collection_name).find_one(field)

    def get_all_data(self, collection_name):
        return self.get_collection(collection_name).find()

    def get_sort_data(self, collection_name, filters, fields, sort_field, limit):
        return self.get_collection(collection_name).find(filters, fields).sort(sort_field).limit(limit)

    def db_close(self):
        self._client.close()

# 提供一个全局方法获取数据库
def get_db():
    mongo = MongoDBClient()
    return mongo.get_database()

# 提供一个全局方法获取集合
def get_collection(collection_name):
    mongo = MongoDBClient()
    return mongo.get_collection(collection_name)


def save_chat(chat_record):
    mongo = MongoDBClient()
    mongo.insert_one(collection_name=config.MONGODB_COLLECTION, data=chat_record)

def save_chats(chat_records):
    mongo = MongoDBClient()
    mongo.insert_many(collection_name=config.MONGODB_COLLECTION, data=chat_records)

def get_history(filters, fields, limit: int):
    mongo = MongoDBClient()
    return mongo.get_sort_data(collection_name=config.MONGODB_COLLECTION, filters=filters, fields=fields,
                               sort_field=[("_id", 1)], limit=limit)

def get_history_reverse(filters, fields, limit: int):
    mongo = MongoDBClient()
    doc = mongo.get_sort_data(collection_name=config.MONGODB_COLLECTION, filters=filters, fields=fields,
                        sort_field=[("_id", -1)], limit=limit)
    return list(reversed(doc.to_list()))

def mongo_close():
    mongo = MongoDBClient()
    mongo.db_close()