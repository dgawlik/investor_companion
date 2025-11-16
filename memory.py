

from __future__ import annotations

import re
import os
import numpy as np
import threading
from urllib import response
import xmltodict
from typing import TYPE_CHECKING

from fastembed import TextEmbedding


from google.adk.models.llm_response import LlmResponse
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.genai import types

from datetime import datetime


import logging


def event_to_text(event: any) -> str:
    """Converts an event to text for embedding."""
    parts = []


    responses = [event]
    if type(event) is list:
        responses = event

    for e in responses:
        if e.content and e.content.parts:
            for part in e.content.parts:
                if part.text:
                    parts.append(part.text)
    
    return '\n'.join(parts)



retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1, # Initial delay before first retry (in seconds)
    http_status_codes=[429, 500, 503, 504] # Retry on these HTTP errors
)


embedding_model = TextEmbedding()


summarizer = Agent(
    name="summarizer_agent",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    description="Summarize in information dense paragraph what recent response from other Llm was about",
    instruction="You are a summarizer. Summarize in information dense paragraph what recent response from other Llm was about",
)

runner = InMemoryRunner(agent=summarizer)




async def add_last_event_to_memory(llm_response: LlmResponse) -> None:


    wrapper = {}
    

    with open('./memory.xml', 'r', encoding='utf-8') as f:
        wrapper['xml'] = xmltodict.parse(f.read())

    with open('./memory.xml', 'w', encoding='utf-8') as f:
        event = llm_response

        xmlmem = wrapper['xml']
            
        if event.content and event.content.parts:

            c = event_to_text(event)

            logging.info(f"Adding to memory: {c}")

            summary = await runner.run_debug("Summarize the following content into one concise paragraph:\n" + c)
            summary = event_to_text(summary)
            embedding = list(embedding_model.embed(summary))[0]


            logging.info(f"Summary: {summary}")

            elems = None

            if 'event' not in xmlmem['root']:
                elems = []
            elif not isinstance(xmlmem['root']['event'], list):
                elems = [xmlmem['root']['event']]
            else:
                elems = xmlmem['root']['event']

            elems.append({
                'summary': summary,
                'timestamp': datetime.now().isoformat(),
                'content': c
            })

            logging.info(f"Memory size: {len(elems)}")

            xmlmem['root'] = {'event': elems}

            if not hasattr(xmlmem['root']['event'][-1], 'embedding'):
                xmlmem['root']['event'][-1]['embedding'] = []
                enc_embedding = ";".join([str(e) for e in embedding])
                xmlmem['root']['event'][-1]['embedding'] = enc_embedding

        f.truncate()
        f.write(xmltodict.unparse(xmlmem, pretty=True))
        f.flush()

    return None


def search_memory(
      query: str
  ) -> list[str]:
    """Searches memory for events similar via embedding to query.
    
    Args:
        query: The query string to search for. It is summarized.
        
    Returns:
        A list of event contents that are similar to the query."""

    with open('./memory.xml', 'r', encoding='utf-8') as f:
        xmlmem = xmltodict.parse(f.read())

        query_embedding = list(embedding_model.embed(query))[0]

        response = []

        for event in xmlmem['root'].get('event', []):
            if not isinstance(event, dict):
                continue
            event_embedding = event.get('embedding', "")
            if not event_embedding:
                continue
            e = [float(x) for x in event_embedding.split(";") if x]

            cosine = np.dot(query_embedding, e) / (np.linalg.norm(query_embedding) * np.linalg.norm(e))

            logging.debug(f"Cosine similarity with event '{event.get('summary', '')}': {cosine}")


            if cosine > 0.6:
                logging.info(f"Matched event with similarity {cosine}: {event.get('summary', '')}")
                response.append(event.get('content', ''))

    return response
