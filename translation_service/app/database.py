from typing import List
from bson import ObjectId
from pymongo import MongoClient
import threading
from translation_service.app.config import MONGODB_URI, MONGODB_DB_NAME, MONGODB_MAX_POOL_SIZE, MONGODB_COLLECTION
from translation_service.app.models import TranslationResponse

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
        self._client = MongoClient(MONGODB_URI, maxPoolSize=MONGODB_MAX_POOL_SIZE)
        self.db = self._client[MONGODB_DB_NAME]

    # 获取数据库
    def get_database(self):
        return self.db

    # 获取集合
    def get_collection(self, collection_name):
        return self.db[collection_name]

    # CRUD操作
    def insert_one(self, collection_name, data):
        return self.get_collection(collection_name).insert_one(data)

    def update_one(self, collection_name, field, value):
        return self.get_collection(collection_name).update_one(field, value)

    def delete_one(self, collection_name, data):
        return self.get_collection(collection_name).delete_one(data)

    def delete_collection(self, collection_name):
        return self.get_collection(collection_name)

    def get_one(self, collection_name, field):
        return self.get_collection(collection_name).find_one(field)

    def get_all_data(self, collection_name):
        return self.get_collection(collection_name).find()

    def get_sort_data(self, collection_name, filters, field, sort_field, limit):
        print(filters, field, limit)
        return self.get_collection(collection_name).find(filters, field).sort(sort_field).limit(limit)





# ---- 工具函数：转换 ObjectId ----
def convert_object_id(doc: dict) -> dict:
    """把 Mongo 文档里的 ObjectId 转成 str"""
    if "_id" in doc and isinstance(doc["_id"], ObjectId):
        doc["_id"] = str(doc["_id"])
    return doc

# 提供一个全局方法获取数据库
def get_db():
    mongo = MongoDBClient()
    return mongo.get_database()

# 提供一个全局方法获取集合
def get_collection(collection_name):
    mongo = MongoDBClient()
    return mongo.get_collection(collection_name)

def save_translation(translation_record):
    mongo = MongoDBClient()
    mongo.insert_one(collection_name=MONGODB_COLLECTION, data=translation_record)

def get_translations(filters, limit: int) -> List[TranslationResponse]:
    mongo = MongoDBClient()
    field = {"user_id":1, "source_txt":1, "target_txt":1, "_id": 0}
    print(filters, field, limit)
    docs = mongo.get_sort_data(collection_name=MONGODB_COLLECTION, filters=filters, field=field, sort_field=[("_id", -1)], limit=limit)
    return [TranslationResponse(**convert_object_id(doc)) for doc in docs]
