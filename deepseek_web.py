# doubao_web.py
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
import os
from deepseek_bot import DeepseekBot   # 确保这个文件和类存在

app = FastAPI(title="Deepseek自动化接口")

# 初始化浏览器（整个服务生命周期只启动一次）
bot = DeepseekBot()

class ChatRequest(BaseModel):
    text: str = None
    new_chat: bool = False
    flag: bool = False

@app.post("/chat")
async def chat(request: ChatRequest):
    """发送消息给Deepseek并返回回复"""
    try:
        reply, clipboard_content = bot.send_message(message=request.text, new_chat=request.new_chat,flag=request.flag)
        return {
            "success": True,
            "reply": reply,
            "clipboard_content": clipboard_content,
            "status": "success"
        }
    except Exception as e:
        return {
            "success": False,
            "reply": "",
            "error": str(e),
            "clipboard_content": None
        }

@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok", "browser": "running"}

if __name__ == "__main__":
    print("🚀 FastAPI 服务启动中... 访问 http://127.0.0.1:8000")
    print("豆包聊天接口: POST /chat")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )