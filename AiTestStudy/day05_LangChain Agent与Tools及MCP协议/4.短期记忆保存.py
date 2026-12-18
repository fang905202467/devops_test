# 1. 导入相关库
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

# 2. 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 3. 创建记忆管理器
checkpointer = InMemorySaver()

# 创建智能体的时候关联上记忆管理器
agent = create_agent(
    model=model,
    tools=[],
    checkpointer=checkpointer
)

# 4. 使用 thread_id（会话id） 维护对话上下文
config = {"configurable": {"thread_id": "conversation-1"}}

# 5. 第一次交互
response = agent.invoke(
    {"messages": [{"role": "user", "content": "我的名字是张三"}]},
    config
)
print("第一次交互结果：")
print(response["messages"][-1].content)

# 6. 第二次交互（会记住之前的对话）
response = agent.invoke(
    {"messages": [{"role": "user", "content": "你还记得我叫什么名字么？"}]},
    config  # 使用相同的 thread_id
)
print("第二次交互结果：")
print(response["messages"][-1].content)