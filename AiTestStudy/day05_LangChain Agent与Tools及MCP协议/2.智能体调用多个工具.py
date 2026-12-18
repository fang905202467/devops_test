# 1. 导入相关库
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

# 2. 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 3. 定义多个工具（使用 @tool 装饰器）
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

@tool
def calculate(expression: str) -> str:
    """执行数学计算。
    
    这个工具可以计算数学表达式的结果。
    
    Args:
        expression: 数学表达式，如 "2 + 2"、"10 * 5"、"(15+22)/2"
    
    Returns:
        计算结果
    """
    try:
        result = eval(expression)
        return f"计算结果：{result}"
    except Exception as e:
        return f"计算错误：{str(e)}"

# 4. 创建 Agent（传入多个工具）
agent = create_agent(
    model=model,
    tools=[get_weather, calculate],  # 传入多个工具
    system_prompt="你是一个智能助手，可以查询天气、执行数学计算。"
)

# ============================================================
# 案例1：多工具协作 - 温度计算
# ============================================================
# print("\n【案例1】多工具协作 - 查询天气并计算平均温度")
# print("-"*60)

# result = agent.invoke({
#     "messages": [HumanMessage("北京的天气是多少度？请计算最高温和最低温的平均值")]
# })
# print(f"Agent: {result['messages'][-1].content}")

# ============================================================
# 案例2：多城市温度对比计算
# ============================================================
# print("\n【案例2】多城市温度对比")
# print("-"*60)

# result = agent.invoke({
#     "messages": [HumanMessage("告诉我北京和上海的天气，然后计算它们的平均温度差")]
# })
# print(f"Agent: {result['messages'][-1].content}")


# ============================================================
# 案例3：条件判断与计算
# ============================================================
print("\n【案例3】智能决策 - 条件判断")
print("-"*60)

result = agent.invoke({
    "messages": [HumanMessage("比较北京、上海、广州三个城市的温度，找出最高温和最低温，并计算温差")]
})
print(f"Agent: {result['messages'][-1].content}")