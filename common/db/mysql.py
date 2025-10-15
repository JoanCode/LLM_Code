import atexit
import threading
import pymysql
from pymysql import OperationalError
from dbutils.pooled_db import PooledDB

db_config = {'host': 'localhost','port': 3307, 'user': 'user01', 'password': '123@456', 'database': 'LLM'}

class MysqlDBClient(object):
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(MysqlDBClient, cls).__new__(cls, *args, **kwargs)
                    cls._instance._init_pool()
                    # 注册实例方法
                    atexit.register(cls._instance.close_pool)
        return cls._instance

    def _init_pool(self):
        """初始化连接池"""
        try:
            self._pool = PooledDB(
                creator=pymysql,
                maxconnections=10,  # 连接池最大连接数量
                mincached=2,  # 初始化时创建的连接数
                maxcached=5,  # 连接池中空闲连接的最大数量
                maxshared=3,  # 共享连接的最大数量
                blocking=True,  # 连接池满时是否阻塞等待
                **db_config
            )
            print("数据库连接池初始化成功")
        except OperationalError as e:
            print(f"数据库连接池初始化失败: {e}")
            self._pool = None

    def get_conn(self):
        """从连接池获取连接"""
        if self._pool is None:
            self._init_pool()
        try:
            return self._pool.connection()
        except Exception as e:
            print(f"获取数据库连接失败: {e}")
            return None

    def close_conn(self, conn):
        """释放连接回连接池"""
        if conn:
            try:
                conn.close()  # 使用连接池时，close()方法会将连接放回池中
                print("连接归还给连接池")
            except Exception as e:
                print(f"释放数据库连接失败: {e}")

    def close_pool(self):
        """退出程序时，释放连接池资源"""
        if self._pool:
            self._pool.close()
            print("释放mysql数据库连接池资源")


    def query_one(self, sql, params=None):
        conn = None
        try:
            conn = self.get_conn()
            if conn is None:
                return None
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone()
        except OperationalError as e:
            print(f"数据库查询错误: {e}")
        finally:
            if conn:
                self.close_conn(conn)


# if __name__ == "__main__":
    # MysqlDBClient()