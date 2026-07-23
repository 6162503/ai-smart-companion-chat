from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine


#创建 FastAPI 实例
app = FastAPI()

#1.创建异步引擎
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_first?charset=utf8"
engine = create_async_engine(ASYNC_DATABASE_URL)
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,  #可选，输出 SQl 日志
    pool_size=10, #设置连接池活跃的连接数
    max_overflow=20, #允许的额外的连接数
)



#定义API接口 --> 该函数的返回值表示 API接口 的返回数据 ，接口访问路径为 / ，请求方式为GET
@app.get("/")
def root():
    return {"message": "Hello World"}

#定义API接口
@app.get("/users")
def get_users():
    return [
        {"id":1,"name": "ff"},
        {"id":2,"name": "qq"}
    ]

#启动服务---> uvicron: Python中的轻量级服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)