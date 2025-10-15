import common.db.mysql as mysql

def main():
    mysql_conn = mysql.MysqlDBClient()
    print(mysql_conn.query_one("select 1"))

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)
