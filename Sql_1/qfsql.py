import pandas as pd
import pymysql

class qfsql:
    def data_fetcher_maidian(self,stmt,chunksize=''):
        try:
            con = pymysql.connect(host='172.29.105.152',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_event_tracking', charset='utf8')
            if chunksize!='':
                render = pd.read_sql(stmt, con,chunksize=chunksize)
                data=pd.concat(render,axis=0,ignore_index=True)
            else:
                data = pd.read_sql(stmt, con)
            con.close()
            return data
        except Exception as e:
            print('Error: {}'.format(e))

    def data_fetcher_xiaochengxu(self,stmt,chunksize=''):
        try:
            con = pymysql.connect(host='172.29.105.158',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')
            if chunksize != '':
                render = pd.read_sql(stmt, con, chunksize=chunksize)
                data = pd.concat(render, axis=0, ignore_index=True)
            else:
                data = pd.read_sql(stmt, con)
            con.close()
            return data
        except Exception as e:
            print('Error: {}'.format(e))

    def data_fetcher_h5(self,stmt,chunksize=''):
        try:
            con = pymysql.connect(host='172.29.105.93',
                                  port=3306,
                                  user='mlh_read',
                                  password='5pw7t5pd1qxtloix3wps7h4nrcthgkfr',
                                  database='maolehui', charset='utf8')
            if chunksize != '':
                render = pd.read_sql(stmt, con, chunksize=chunksize)
                data = pd.concat(render, axis=0, ignore_index=True)
            else:
                data = pd.read_sql(stmt, con)
            con.close()
            return data
        except Exception as e:
            print('Error: {}'.format(e))

    def data_fetcher_analyse(self,stmt,chunksize=''):
        try:
            con = pymysql.connect(host='172.29.105.44',
                                  port=3306,
                                  user='mlh_analyse',
                                  password='s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB',
                                  database='mlh_', charset='utf8')
            if chunksize != '':
                render = pd.read_sql(stmt, con, chunksize=chunksize)
                data = pd.concat(render, axis=0, ignore_index=True)
            else:
                data = pd.read_sql(stmt, con)
            con.close()
            return data
        except Exception as e:
            print('Error: {}'.format(e))



    def data_fetcher_member_login(self,stmt,chunksize=''):
        try:
            con = pymysql.connect(host='172.29.105.152',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_log', charset='utf8')
            if chunksize!='':
                render = pd.read_sql(stmt, con,chunksize=chunksize)
                data=pd.concat(render,axis=0,ignore_index=True)
            else:
                data = pd.read_sql(stmt, con)
            con.close()
            return data
        except Exception as e:
            print('Error: {}'.format(e))