from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
import sqlite3

load_dotenv()

# 1. 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 2. 创建 SQLite 持久化存储
conn = sqlite3.connect("agent_memory.db", check_same_thread=False)
checkpointer = SqliteSaver(conn)
checkpointer.setup()  # 初始化数据库表（首次运行必需）

# 3. 创建 Agent
agent = create_agent(
    model=model,
    tools=[],
    checkpointer=checkpointer
)

# 4. 使用 thread_id 进行会话管理
config = {"configurable": {"thread_id": "user-001"}}

# 第一次对话
# response = agent.invoke(
#     {"messages": [{"role": "user", "content": "我的名字是张三"}]},
#     config
# )
# print(f"对话1: {response['messages'][-1].content}\n")

# # 第二次对话（会从数据库加载历史）
# response = agent.invoke(
#     {"messages": [{"role": "user", "content": "你还记得我叫什么名字么？"}]},
#     config
# )
# print(f"对话2: {response['messages'][-1].content}\n")

# 5. 切换会话（使用不同的 thread_id）
config_new = {"configurable": {"thread_id": "user-002"}}
response = agent.invoke(
    {"messages": [{"role": "user", "content": "你知道我是谁吗？"}]},
    config_new
)
print(f"新会话: {response['messages'][-1].content}")
# 输出：不知道，因为这是一个新的会话