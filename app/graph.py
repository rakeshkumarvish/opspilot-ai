import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

from app.state import IncidentState

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


def incident_agent(state: IncidentState):
    response = llm.invoke(
        f"""
        You are a DevOps Incident Classification Agent.

        Analyze this incident:
        {state['incident']}

        Identify the incident category and severity.
        Do not invent facts.
        """
    )

    return {"classification": response.content}


def root_cause_agent(state: IncidentState):
    response = llm.invoke(
        f"""
        You are a Senior DevOps Engineer.

        Incident:
        {state['incident']}

        Classification:
        {state['classification']}

        Identify possible root causes.
        Separate confirmed facts from hypotheses.
        """
    )

    return {"root_cause": response.content}


def solution_agent(state: IncidentState):
    response = llm.invoke(
        f"""
        You are a DevOps Solution Architect.

        Incident:
        {state['incident']}

        Root cause analysis:
        {state['root_cause']}

        Recommend troubleshooting steps.

        IMPORTANT:
        - Do not execute commands.
        - Do not delete data.
        - Do not restart production services.
        - Require human approval for sensitive actions.
        """
    )

    return {"recommendation": response.content}


def build_graph():

    workflow = StateGraph(IncidentState)

    workflow.add_node("incident_agent", incident_agent)
    workflow.add_node("root_cause_agent", root_cause_agent)
    workflow.add_node("solution_agent", solution_agent)

    workflow.add_edge(START, "incident_agent")
    workflow.add_edge("incident_agent", "root_cause_agent")
    workflow.add_edge("root_cause_agent", "solution_agent")
    workflow.add_edge("solution_agent", END)

    return workflow.compile()


opspilot = build_graph()