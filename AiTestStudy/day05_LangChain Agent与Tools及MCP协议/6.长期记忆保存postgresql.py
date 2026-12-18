"""
LangGraph Checkpoint PostgreSQL 持久化存储示例
使用 PostgreSQL 保存 Agent 的对话历史，支持多会话管理
"""
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.postgres import PostgresSaver
from dotenv import load_dotenv

load_dotenv()

# 1. 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 2. 创建 PostgreSQL 持久化存储，修改下面的连接字符串为你的 PostgreSQL 配置
POSTGRES_DSN = "postgresql://lemon:123456@192.168.5.10:5432/testdb"

# 使用连接字符串创建 checkpointer（from_conn_string 返回上下文管理器），使用 with 语句来管理连接
with PostgresSaver.from_conn_string(POSTGRES_DSN) as checkpointer:
    # 初始化数据库表（首次运行必需）
    checkpointer.setup()
    
    # 3. 创建 Agent
    agent = create_agent(
        model=model,
        tools=[],
        checkpointer=checkpointer
    )
    
    # 4. 使用 thread_id 进行会话管理
    config = {"configurable": {"thread_id": "user-001"}}
    
    # 第一次对话
    # print("\n" + "=" * 60)
    # print("第一次对话（新会话）")
    # print("=" * 60)
    # response = agent.invoke(
    #     {"messages": [{"role": "user", "content": "我的名字是张三"}]},
    #     config
    # )
    # print(f"对话1: {response['messages'][-1].content}\n")
    
    # 第二次对话（会从数据库加载历史）
    print("=" * 60)
    print("第二次对话（同一会话，会记住历史）")
    print("=" * 60)
    response = agent.invoke(
        {"messages": [{"role": "user", "content": "你还记得我叫什么名字么？"}]},
        config
    )
    print(f"对话2: {response['messages'][-1].content}\n")
    
    # 5. 切换会话（使用不同的 thread_id）
    # print("=" * 60)
    # print("新会话（不同的 thread_id，不会记住之前的历史）")
    # print("=" * 60)
    # config_new = {"configurable": {"thread_id": "user-002"}}
    # response = agent.invoke(
    #     {"messages": [{"role": "user", "content": "你知道我是谁吗？"}]},
    #     config_new
    # )
    # print(f"新会话: {response['messages'][-1].content}")
    # print("\n说明：新会话不知道之前的信息，因为使用了不同的 thread_id")