import os
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch 
from dotenv import load_dotenv

load_dotenv()

# 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 设置 Tavily API Key（从环境变量读取，或直接设置）
# 在.env文件中设置 TAVILY_API_KEY

# 创建搜索工具
search_tool = TavilySearch(
    max_results=3,  # 返回最多3个搜索结果
    search_depth="advanced"  # 搜索深度：basic 或 advanced
)

# 创建 Agent
agent = create_agent(
    model=model,
    tools=[search_tool],
    system_prompt="你是一个有用的助手，可以帮助用户搜索最新信息。"
)

# 执行
result = agent.invoke({
    "messages": [{"role": "user", "content": "2024年诺贝尔物理学奖得主是谁？"}]
})

print(result["messages"][-1].content)