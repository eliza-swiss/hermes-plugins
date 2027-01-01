"""Flüchtige Modellanzeige. Hermes kopiert den Auftragskontext in seine Arbeitsthreads."""

from __future__ import annotations

import asyncio
from contextvars import ContextVar
from typing import Optional

_current: ContextVar[Optional[Activity]] = ContextVar("eliza_activity", default=None)
_pending_effort = ContextVar("eliza_pending_effort", default=None)


def _label(value) -> str:
    if not isinstance(value, str):
        return ""
    text = "".join(c for c in value.partition("\n")[0] if c.isprintable()).strip()
    return text if len(text) <= 100 else text[:99] + "…"


BACKGROUND_IDLE_SECONDS = 600
EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")
EFFORT_PATHS = (
    ("extra_body", "extra_body", "google", "thinking_config", "thinking_level"),
    ("extra_body", "thinking_config", "thinkingLevel"),
    ("extra_body", "reasoning", "effort"),
    ("extra_body", "reasoning_effort"),
    ("reasoning", "effort"),
    ("reasoning_effort",),
    ("output_config", "effort"),
)


def _body_effort(body):
    for path in EFFORT_PATHS:
        value = body
        for key in path:
            if not isinstance(value, dict) or key not in value:
                break
            value = value[key]
        else:
            return value if value in EFFORTS else ""
    return ""


def _remember_effort(platform="", session_id="", model="", api_request_id="", request=None, **_):
    # Hermes kürzt grosse API-Aufrufe vor pre_api_request. Nur Kennung und
    # Stufe im Auftragskontext merken, die Anfrage unverändert lassen.
    if _current.get() and platform in ("eliza-chat", "subagent") and api_request_id:
        key = (platform, session_id, model, api_request_id)
        _pending_effort.set((key, _body_effort(request)))


class Activity:
    def __init__(self, adapter, request, topic):
        self.adapter = adapter
        self.chat = adapter._dm
        self.key = {"request": request}
        if topic:
            self.key["topic"] = topic
        self.loop = asyncio.get_running_loop()
        self.model = ""
        self.effort = ""
        self.children = {}
        self.changed = asyncio.Event()
        self.closed = False
        self.started = False
        self.background_until = None

    def finish(self, success):
        # Bei asynchroner Delegation antwortet der Hauptagent vor seinen Unteragenten.
        if success and self.children:
            # Auch ohne Stop-Ereignis endet die Anzeige nach zehn Minuten ohne Aktivität.
            self.background_until = self.loop.time() + BACKGROUND_IDLE_SECONDS
            if any(c["status"] == "running" for c in self.children.values()):
                return  # Der nächste Stand kommt über den Unteragenten oder die periodische Meldung.
        else:
            self.closed = True
        self.changed.set()

    def update(self, session, model="", task="", status="", effort=""):
        if self.closed:
            return
        if session is None:
            if not model or (self.model, self.effort) == (model, effort):
                return
            self.model, self.effort = model, effort
        else:
            if not session or (session not in self.children and len(self.children) >= 64):
                return
            if self.background_until is not None:
                self.background_until = self.loop.time() + BACKGROUND_IDLE_SECONDS
            child = self.children.setdefault(session, {"task": "", "status": "running"})
            before = child.copy()
            if model:
                child["model"] = model
                if effort:
                    child["effort"] = effort
                else:
                    child.pop("effort", None)
            if task:
                child["task"] = task
            if status in ("completed", "failed", "interrupted"):
                child["status"] = status
            if child == before:
                return
        if self.model and not self.started:
            self.started = True
            self.adapter._spawn(self.publish())
        self.changed.set()

    async def publish(self):
        # Pro Anfrage höchstens ein Versand gleichzeitig. Kurze Schübe zusammenfassen.
        last = None
        while not self.adapter._closing and self.chat == self.adapter._dm:
            self.changed.clear()
            if self.background_until is not None and self.loop.time() >= self.background_until:
                self.closed = True
            if self.closed and last is None:
                return
            data = dict(self.key)
            if self.closed:
                data["done"] = True
            else:
                data.update(model=self.model, children=[dict(c) for c in self.children.values()])
                if self.effort:
                    data["effort"] = self.effort
                if self.background_until is not None and all(c["status"] != "running" for c in self.children.values()):
                    # Noch den letzten Stand senden, danach die Blase schliessen.
                    self.closed = True
                    if data == last:
                        continue
            try:
                last = data
                await self.adapter._call("activity", timeout=5, conversationId=self.chat, activity=data)
            except Exception:
                pass  # Anzeige ist optional, Antworten bleiben unabhängig davon.
            if data.get("done"):
                return
            if not self.closed:
                try:
                    await asyncio.wait_for(self.changed.wait(), timeout=20)
                except asyncio.TimeoutError:
                    pass
                if not self.closed:
                    await asyncio.sleep(0.15)


def begin(adapter, event):
    _current.set(None)
    _pending_effort.set(None)
    seq = str(event.message_id or "")
    if (event.source.chat_id == adapter._dm and seq.isdecimal() and
            getattr(adapter.config, "typing_indicator", True)):
        _current.set(Activity(adapter, int(seq), event.source.thread_id))


def finish(*, success):
    activity = _current.get()
    _current.set(None)
    _pending_effort.set(None)
    if activity:
        activity.finish(success)


def _update(session, *, model="", task="", status="", effort=""):
    activity = _current.get()
    if activity and not activity.closed:
        activity.loop.call_soon_threadsafe(activity.update, session, model, task, status, effort)


def _model(platform="", session_id="", model="", request=None, api_request_id="", middleware_trace=None, **_):
    if not _current.get():
        return
    effort = ""
    if isinstance(request, dict):
        if not request.get("_truncated"):
            effort = _body_effort(request.get("body"))
        elif api_request_id and not middleware_trace:
            # Bei einer Umschreibung durch andere Plugins könnte die Stufe
            # inzwischen abweichen. Nie Text aus der Vorschau auswerten.
            pending = _pending_effort.get()
            if pending and pending[0] == (platform, session_id, model, api_request_id):
                effort = pending[1]
    if platform == "eliza-chat":
        _update(None, model=_label(model), effort=effort)
    elif platform == "subagent" and session_id:
        _update(session_id, model=_label(model), effort=effort)


def _stop(child_session_id="", child_status="", **_):
    if child_session_id:
        _update(child_session_id, status=child_status)


def register(ctx):
    if not hasattr(ctx, "register_hook"):
        return

    def start(child_session_id="", child_goal="", child_role="", **_):
        if not child_session_id or not _current.get():
            return
        # Fehlt der Hermes-Filter für Zugangsdaten, nur die Rolle zeigen.
        try:
            task = _label(ctx.redact_text(child_goal, force=True))
        except Exception:
            task = ""
        _update(child_session_id, task=task or _label(child_role))

    if hasattr(ctx, "register_middleware"):
        ctx.register_middleware("llm_request", _remember_effort)
    ctx.register_hook("pre_llm_call", _model)
    ctx.register_hook("pre_api_request", _model)
    ctx.register_hook("subagent_start", start)
    ctx.register_hook("subagent_stop", _stop)
