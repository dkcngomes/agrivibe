# Project: AgriVibes MCP Multi Agent Orchestration
# Maintained By: D.K.C.N Gomes
# Year: 2026

"""The conversation list: opening the page, opening, starting and deleting conversations.

Every handler that changes the open conversation returns the same five values, in the order of
`conversation` in app.py: the chat, the thread id, the turns, the header and the sidebar list.
"""

import gradio as gr

import settings
from api import client
from api.client import BackendUnavailable, ConversationNotFound
from api.models import Turn
from contracts import messages, page


def header_for(turns: list[Turn], online: bool | None = True) -> str:
    """The line above the chat: the first question, and the field last saved in memory."""
    field = next((turn.field_id for turn in reversed(turns) if turn.field_id), None)
    return page.header(turns[0].message if turns else None, field, online)


def thread_list(selected: str | None):
    """The sidebar's conversations, freshly loaded, with one selected. Unchanged if the backend is down."""
    try:
        return gr.Radio(choices=page.thread_choices(client.agrivibe.list_threads()), value=selected)
    except BackendUnavailable:
        return gr.skip()


def opened(thread_id: str, timezone: str | None = None):
    """One saved conversation, loaded from the backend."""
    thread = client.agrivibe.get_thread(thread_id)
    return messages.chat_messages(thread.history, timezone=timezone), thread_id, thread.history, header_for(thread.history), thread_list(thread_id)


def fresh():
    """A new, empty conversation. The backend still remembers the farmer's field from earlier ones."""
    return [], None, [], header_for([]), thread_list(None)

# Include time zone 
def on_load(request: gr.Request, timezone: str | None = None):
    """Fills the page when it opens, with the conversation the URL names (`?thread=<id>`).

    The URL is the only place the open conversation is kept, so a refresh, a bookmark or a shared
    link all reopen it. Returns the offline alert first, then the five conversation values.
    """
    url_thread_id = request.query_params.get("thread") or None
    if not client.agrivibe.is_up():
        offline = gr.Markdown(page.offline_alert(settings.API), visible=True, elem_classes="app-alert")
        # Keep the URL's thread: once the backend is back, a reload reopens the conversation.
        return offline, [], url_thread_id, [], header_for([], online=False), gr.skip()
    if url_thread_id:
        try:
            return gr.Markdown(visible=False, elem_classes="app-alert"), *opened(url_thread_id, timezone)
        except BackendUnavailable:  # deleted, or never existed: start fresh, and the URL drops it
            pass
    return gr.Markdown(visible=False, elem_classes="app-alert"), *fresh()

# Include time zone 
def open_thread(thread_id: str | None, timezone: str | None = None):
    """Opens the conversation picked in the sidebar."""
    if not thread_id:
        return (gr.skip(),) * 5
    try:
        return opened(thread_id, timezone)
    except BackendUnavailable as error:
        gr.Warning(str(error))
        return fresh() # Reload Application State, clear the chat, and reload the sidebar list


def delete_thread(thread_id: str | None):
    """Deletes the open conversation, after the browser asked the farmer to confirm."""
    if not thread_id:
        return (gr.skip(),) * 5
    try:
        client.agrivibe.delete_thread(thread_id)
    except ConversationNotFound:
        pass  # already gone
    except BackendUnavailable as error:
        gr.Warning(str(error))
        return (gr.skip(),) * 5
    gr.Info("Conversation deleted.")
    return fresh() # Reload Application State, clear the chat, and reload the sidebar list
