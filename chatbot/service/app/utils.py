from bson import ObjectId

# ---- 工具函数：转换 ObjectId ----
def convert_object_id(doc: dict) -> dict:
    """把 Mongo 文档里的 ObjectId 转成 str"""
    if "_id" in doc and isinstance(doc["_id"], ObjectId):
        doc["_id"] = str(doc["_id"])
    return doc
