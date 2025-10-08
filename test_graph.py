from langgraph.graph import StateGraph, START, END
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.output_parsers import OutputFixingParser
import os
from pydantic import BaseModel, Field
from typing import TypedDict, Annotated
import operator

# Sample essay
e = """India in the Age of AI
... (rest of essay unchanged) ...
"""

load_dotenv()
os.getenv("HUGGINGFACEHUB_API_TOKEN")

class llmState(BaseModel):
    feedback: str = Field(description="Detailed Feedback")
    score: int = Field(description="Score out of 10", le=10, ge=0)

# Model setup (unchanged)
Endpoint = HuggingFaceEndpoint(
    repo_id="google/gemma-2-2b-it",
    task="text-generation"
)
model = ChatHuggingFace(llm=Endpoint)

# Normal parser
base_parser = PydanticOutputParser(pydantic_object=llmState)

# Fixing parser to repair bad JSON automatically
parser = OutputFixingParser.from_llm(parser=base_parser, llm=model)

class UPSCState(TypedDict):
    essay: str
    depth: str
    clarity: str
    language: str
    scores: Annotated[list[int], operator.add]
    summary: str
    avg_score: int

def language(state: UPSCState):
    essay = state['essay']
    prompt = PromptTemplate(
        template="Evaluate the language quality of the following essay and provide a feedback and assign a score out of 10. Essay: {essay} \n {format_instructions}",
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    chain = prompt | model | parser
    result = chain.invoke({"essay": essay})
    return {"language": result.feedback, "scores": [result.score]}

def depth(state: UPSCState):
    essay = state['essay']
    prompt = PromptTemplate(
        template="Evaluate the depth of analysis of the following essay and provide a feedback and assign a score out of 10. Essay: {essay}  \n {format_instructions}",
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    chain = prompt | model | parser
    result = chain.invoke({"essay": essay})
    return {"depth": result.feedback, "scores": [result.score]}

def clarity(state: UPSCState):
    essay = state['essay']
    prompt = PromptTemplate(
        template="Evaluate the clarity of thought of the following essay and provide a feedback and assign a score out of 10. Essay: {essay}  \n {format_instructions}",
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    chain = prompt | model | parser
    result = chain.invoke({"essay": essay})
    return {"clarity": result.feedback, "scores": [result.score]}

def summary(state: UPSCState):
    c = state['clarity']
    d = state['depth']
    l = state['language']
    prompt = PromptTemplate(
        template="Based on the following feedbacks create a summarized feedback \n language feedback - {l} \n clarity feedback - {c} \n depth feedback - {d} \n {format_instructions}",
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    chain = prompt | model | parser
    result = chain.invoke({"c": c, "d": d, "l": l})
    average = (sum(state['scores'])) / len(state["scores"])
    return {"summary": result.feedback, "avg_score": average}

# Build graph
graph = StateGraph(UPSCState)
graph.add_node("language_check", language)
graph.add_node("depth_check", depth)
graph.add_node("clarity_check", clarity)
graph.add_node("summary", summary)

graph.add_edge(START, "language_check")
graph.add_edge(START, "clarity_check")
graph.add_edge(START, "depth_check")
graph.add_edge("language_check", "summary")
graph.add_edge("clarity_check", "summary")
graph.add_edge("depth_check", "summary")
graph.add_edge("summary", END)

workflow = graph.compile()

# Example run
# result = workflow.invoke({"essay": e})
# print(result)
