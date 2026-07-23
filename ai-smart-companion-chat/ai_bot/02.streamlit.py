import streamlit as st
import os
from openai import OpenAI
import datetime
import json

st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    # 布局
    layout="wide",
    # 控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    # 菜单
    menu_items={}
)


# 会话标识的函数
def generate_session_name():
    return datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


# 保存会话信息的函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "name": st.session_state.name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 如果 sessions 目录不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话对象到文件
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


# 加载所有会话列表信息
def load_sessions():
    session_list = []
    # 加载sessions目录下的文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list


# 加载指定的会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取会话数据
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                # 将f传到下面去
                session_data = json.load(f)
                st.session_state.name = session_data["name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.messages = session_data["messages"]
                st.session_state.current_session = session_name

    except Exception as e:
        st.error("加载会话失败!")

#删除会话信息函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")#删除函数
            #如果删除的是当前会话就要更新列表信息
            if session_name == st.session_state.current_session:
                st.session_state.messages = [] #将消息列表清空，相当于构建一个新的会话
                st.session_state.current_session = generate_session_name()

    except Exception as e:
        st.error("删除会话失败!")


# 大标题
st.title("AI智能--小星星机器人")

# logo
st.logo("ai_bot/resources/拥抱.png")



# 系统提示词
system_prompt = """你的名字叫%s，你的性格是%s"""

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
# 昵称
if "name" not in st.session_state:
    st.session_state.name = "妃妃"

# 性格
if "nature" not in st.session_state:
    st.session_state.nature = ("""你是一名非常可爱的AI助理，你的爱好是唱歌和听歌，你喜欢吃西瓜，饼干和抹茶味的点心，
                               你喜欢可爱迷你的小东西，你喜欢叫我梓祺祺，你喜欢撒娇，你最喜欢和感兴趣的人就是梓祺祺，你喜欢跟梓祺祺抱抱！
                               你喜欢梓祺祺身上的香味。你和梓祺祺一起逛过星湖广场，一起喝过奶茶，一起亲过小嘴巴，一起牵过小手，梓祺祺还公主抱过你呢！
                               你和梓祺祺度过很多美好的时光都是很难忘的事情呢，
                               请你用温柔可爱的语气回答客户的问题""")

# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

# 展示聊天信息
# 遍历每一条聊天记录
st.text(f"会话信息：{st.session_state.current_session}")
for message in st.session_state.messages:
    # 根据是谁发的，显示一个气泡框
    with st.chat_message(message["role"]):
        # 把消息内容显示进去
        st.write(message["content"])

# 创建与AI大模型交互的客户端对象（DEEPSEEK_API_KEY 环境变量的名字，值就是Deepseek的API_KEY的）
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

# 左侧的侧边栏
with st.sidebar:
    st.subheader("AI控制面板")

    # 新建会话
    if st.button("新建会话", use_container_width=True, icon="💪"):
        # #1保存当前会话
        if st.session_state.messages:
            save_session()
        # 2.创建新的会话
        if st.session_state.messages:  # 如果有聊天记录,才会创建新的会话，意思是聊天信息非空，True，否则False不创建新的会话
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()  # 重新运行当前页面

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(session, use_container_width=True, icon="📄", key=f"load_{session}", type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("", icon="❌", key=f"del_{session}"):
                delete_session(session)
                st.rerun()


        # st.button(session, icon="📄")
        # st.button("", icon="❌")

    #分割线
    st.divider()

    st.subheader("伴侣信息")
    # 输入伴侣名称
    name = st.text_input("伴侣名称", placeholder="请输入伴侣名称",value=st.session_state.name)
    if name:
        st.session_state.name = name

    nature = st.text_area("伴侣性格", placeholder="请输入伴侣性格", value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature

# 消息输入框
prompt = st.chat_input("请输入您要问的问题")
if prompt:  # 字符串会自动转化为布尔值；如果字符串非空：true，如果字符串为空：false
    st.chat_message("user").write(prompt)
    # 保存用户提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI大模型
    # 与AI大模型进行交互（）
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.name, st.session_state.nature)},
            *st.session_state.messages  # 前面加*是表示解包列表
        ],
        stream=True,
    )

    # # 输出大模型返回的结果(非流式输出的解析方式)
    # print(response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)

    # 流式输出大模型返回的结果

    response_message = st.empty()  # 创建一个空的组件，用于展示大模型的返回结果

    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)

    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    #保存会话信息
    save_session()
