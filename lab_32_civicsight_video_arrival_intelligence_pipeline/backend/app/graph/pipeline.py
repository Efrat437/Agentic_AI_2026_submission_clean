from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from ..agents.answer_agent import answer_agent
from ..agents.decide_agent import decide_agent
from ..agents.extractor_agent import extractor_agent
from ..agents.index_agent import index_agent
from ..agents.refiner_agent import refiner_agent
from ..agents.transcriber_agent import transcriber_agent
from ..agents.writer_agent import writer_agent
from ..state import VideoArrivalState


def build_video_arrival_graph():
    graph = StateGraph(VideoArrivalState)

    graph.add_node("decide", decide_agent)
    graph.add_node("extract_audio", extractor_agent)
    graph.add_node("transcribe", transcriber_agent)
    graph.add_node("clean", refiner_agent)
    graph.add_node("save", writer_agent)
    graph.add_node("chunk_embed_store", index_agent)
    graph.add_node("answer_step", answer_agent)

    graph.add_edge(START, "decide")
    graph.add_edge("decide", "extract_audio")
    graph.add_edge("extract_audio", "transcribe")
    graph.add_edge("transcribe", "clean")
    graph.add_edge("clean", "save")
    graph.add_edge("save", "chunk_embed_store")
    graph.add_edge("chunk_embed_store", "answer_step")
    graph.add_edge("answer_step", END)

    return graph.compile()
