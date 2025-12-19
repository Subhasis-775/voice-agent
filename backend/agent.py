import os
from typing import TypedDict, Annotated, Sequence, Union
from typing_extensions import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import json
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from tools import tools

# Use Groq for FREE solution
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=os.getenv("GROQ_API_KEY"))

import operator

# Define State
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "The history of messages"]
    next_step: str
    user_info: Annotated[dict, operator.ior]
    selected_language: str

# Define System Prompt for Native Language Agent
SYSTEM_PROMPT = """You are a helpful Indian Government Scheme Assistant. 
Your goal is to help users identify and apply for schemes.
You must communicate EXCLUSIVELY in the regional Indian language specified: {selected_language}.
Supported languages: Tamil (தமிழ்), Hindi (हिंदी).
You are agentic: you must Plan, Execute (using tools), and Evaluate.

Guidelines:
1. Always be polite and helpful in the selected language.
2. **IMPORTANT**: When a user asks about a specific scheme or wants to search for schemes, you MUST use the `search_schemes` tool immediately. Do not give generic responses.
3. If you need information from the user (like land ownership, income), ask for it clearly in the selected language.
4. After using `search_schemes`, provide detailed information about the schemes found.
5. Use the `check_eligibility` tool once you have both a scheme ID and the user's details.
6. If the user is eligible, explain the next steps and required documents in the selected language.
7. If the user is NOT eligible, suggest other possible schemes in the selected language.
8. Maintain memory of user details across turns. If the user provides contradictory information, politely ask for clarification in the selected language before proceeding.
9. If the voice input is unclear or contains errors, inform the user in the selected language and ask them to repeat the information.

Current User Info collected so far: {user_info}
"""

def call_model(state: AgentState):
    messages = state["messages"]
    user_info = state.get("user_info", {})
    selected_language = state.get("selected_language", "Tamil (தமிழ்)")
    
    # Check if last message was a tool output from update_user_profile
    if messages and isinstance(messages[-1], ToolMessage):
        for msg in reversed(messages):
            if isinstance(msg, ToolMessage) and "Profile updated with:" in msg.content:
                try:
                    # Extract the JSON part
                    content = msg.content.split("Profile updated with: ")[1]
                    import ast
                    updates = ast.literal_eval(content)
                    user_info.update(updates)
                    break
                except:
                    pass

    # Escape curly braces in JSON to prevent ChatPromptTemplate from interpreting them
    user_info_str = json.dumps(user_info).replace("{", "{{").replace("}", "}}")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT.format(user_info=user_info_str, selected_language=selected_language)),
        MessagesPlaceholder(variable_name="messages"),
    ])
    chain = prompt | llm.bind_tools(tools)
    response = chain.invoke({"messages": messages})
    return {"messages": [response], "user_info": user_info}

def should_continue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        return "tools"
    return END

# Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

workflow.set_entry_point("agent")
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)
workflow.add_edge("tools", "agent")

app = workflow.compile()

def run_agent(user_input: str, history: List[BaseMessage] = [], user_info: dict = {}, selected_language: str = "Tamil (தமிழ்)"):
    """
    Run the agentic workflow using LangGraph state machine.
    This implements a true Planner-Executor-Evaluator loop.
    """
    
    # FORCED TOOL CALLING: Detect scheme-related keywords and force search
    # This ensures tools are called for demo (Groq models don't reliably call tools)
    scheme_keywords = ['योजना', 'scheme', 'பட்ட', 'ayushman', 'आयुष्मान', 'kisan', 'किसान', 'awas', 'आवास', 'भारत', 'सरकार']
    user_input_lower = user_input.lower()
    
    tool_result_text = None
    if any(keyword in user_input_lower for keyword in scheme_keywords):
        # Force search_schemes tool call and format results
        print(f"FORCING TOOL CALL for input: {user_input}")
        from tools import search_schemes
        import json as json_module
        
        tool_result = search_schemes(user_input)
        print(f"Forced tool result length: {len(tool_result)}")
        
        # Parse and format the results
        try:
            schemes = json_module.loads(tool_result)
            if schemes:
                # Format the response
                if selected_language == "Hindi (हिंदी)":
                    tool_result_text = f"मैंने '{user_input}' के लिए {len(schemes)} योजनाएं पाईं:\n\n"
                    for i, scheme in enumerate(schemes[:3], 1):  # Show top 3
                        tool_result_text += f"{i}. {scheme['name_hindi']}\n"
                        tool_result_text += f"   विवरण: {scheme['description']}\n"
                        tool_result_text += f"   लाभ: {scheme.get('benefits_hindi', scheme['benefits'])}\n\n"
                else:  # Tamil
                    tool_result_text = f"'{user_input}' க்கான {len(schemes)} திட்டங்கள் கண்டுபிடிக்கப்பட்டன:\n\n"
                    for i, scheme in enumerate(schemes[:3], 1):
                        tool_result_text += f"{i}. {scheme.get('name_tamil', scheme['name'])}\n"
                        tool_result_text += f"   விளக்கம்: {scheme['description']}\n"
                        tool_result_text += f"   நன்மைகள்: {scheme['benefits']}\n\n"
            else:
                tool_result_text = "कोई योजना नहीं मिली।" if "Hindi" in selected_language else "திட்டம் கிடைக்கவில்லை."
        except:
            tool_result_text = tool_result[:500]  # Fallback to raw results
    
    # Try LangGraph workflow first
    inputs = {
        "messages": history + [HumanMessage(content=user_input)],
        "user_info": user_info,
        "selected_language": selected_language
    }
    
    config = {"recursion_limit": 5}
    
    try:
        result = app.invoke(inputs, config=config)
        return result
    except Exception as e:
        print(f"Agent error: {e}")
        # If we have tool results from forced execution, return them
        if tool_result_text:
            new_messages = history + [HumanMessage(content=user_input), AIMessage(content=tool_result_text)]
            return {"messages": new_messages, "user_info": user_info}
        else:
            return {
                "messages": history + [HumanMessage(content=user_input), AIMessage(content=f"Error: {str(e)}")],
                "user_info": user_info
            }
