# 1. 导入相关库
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

# 2. 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 3. 定义工具（使用 @tool 装饰器）
@tool
def get_weather(city: str) -> str:
    """返回指定城市的天气信息。
    
    这个工具用于查询城市的当前天气情况。
    
    Args:
        city: 城市名称，如"北京"、"上海"、"广州"
    
    Returns:
        城市的天气信息，包括温度、天气状况等
    """
    weather_data = {
        "北京": "多云，15-22℃",
        "上海": "晴天，18-25℃",
        "广州": "小雨，20-28℃",
    }
    return weather_data.get(city, f"{city}天气信息暂不可用")

# 4. 创建 Agent
agent = create_agent(
    model=model,
    tools=[get_weather],  # 传入工具列表
    system_prompt="你是一个天气助手，可以调用工具帮助用户查询天气。"
)

# 5. 运行 Agent 获得结果
result = agent.invoke({
    "messages": [HumanMessage("上海的天气怎么样？")]
})

# 6. 查看结果
print(result["messages"][-1].content)