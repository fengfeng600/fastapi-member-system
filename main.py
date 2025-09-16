import mysql.connector
con = mysql.connector.connect(
    user = "root",
    password = "123456789",
    host = "localhost",
    database = "fastapi"
)
print("Database Ready")

from fastapi import FastAPI,Body,Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

app = FastAPI()
#準備SessionMiddleware管理使用者狀態
app.add_middleware(SessionMiddleware,secret_key="adasdasdasdsad")
#建立後端Restful API
#會員註冊
@app.post("/api/member")
def signup(body=Body(None)):
    name = body["name"]
    email = body["email"]
    password = body["password"]
    #檢查email是否已經註冊
    cursor = con.cursor()
    cursor.execute("SELECT * FROM member WHERE email=%s",(email,))
    result = cursor.fetchone()
    if result == None:
        cursor.execute("INSERT INTO member(name,email,password) VALUES(%s,%s,%s)",(name,email,password))
        con.commit()
        return {"ok":True}
    else:
        return {"ok":False}
    
#登入帳號的api
@app.put("/api/member/auth")
def signin(request:Request,body = Body(None)):
    email = body["email"]
    password = body["password"]
    cursor = con.cursor()
    cursor.execute("SELECT * FROM member WHERE email=%s AND password=%s",(email,password))
    result = cursor.fetchone()
    if result == None: #資料庫中沒有對應的資料，登入失敗
        request.session["member"]=None 
        return {"ok":False}
    else: #登入成功
        request.session["member"]={
            "name":result[1],
            "email":result[2]
        }
        return {"ok":True}

#檢查登入狀態的api
@app.get("/api/member/auth")
def check_status(request:Request):
    if "member" in request.session and request.session["member"]!=None:
        member = request.session["member"]
        return {"ok":True,"name":member["name"],"email":member["email"]}
    else:
        return {"ok":False}

    
app.mount("/",StaticFiles(directory="pulic",html=True))

