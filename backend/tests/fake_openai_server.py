"""OpenAI Chat Completions처럼 답하는 테스트용 로컬 서버. 실제 API를 부르지 않고 스크립트 전체를 돌린다.

지키는 것:
- 127.0.0.1에만 묶는다. 다른 기기에서 닿지 않는다.
- 응답 ID와 도구 호출 ID가 요청마다 다르다. 실제 서버가 그렇다. 이 서버가 쓰는 Chat Completions
  경로에서는 상수 ID여도 결과가 같았다(메시지 ID가 응답 ID가 아니라 lc_run--…으로 붙는다).
  Responses API(use_responses_api=True)에서는 langchain-openai가 메시지 ID를 응답 ID로 붙여서,
  응답 ID가 같으면 LangGraph가 두 번째 AIMessage로 첫 번째를 덮어쓴다(2026-12-21 실행으로 확인).
  Responses 경로를 더해도 이 서버가 맞게 동작하도록 고유하게 둔다.
- 요청마다 사용량을 응답에 싣고, 받은 요청과 보낸 응답을 함께 기록한다. 테스트가 둘을 맞대어 본다.

응답의 규칙은 문서를 읽고 정했다(키 확인, gpt-6-luna의 도구+추론 거절, 프롬프트 캐시).
테스트마다 다른 모델 행동은 `reply`로 넣는다. 서버에 테스트별 분기를 더하지 않는다.
"""
import itertools
import json
import threading
from collections.abc import Callable
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CACHE_MINIMUM_TOKENS = 1024
COMPLETION_TOKENS = 5
NO_ACCESS_MODEL = "gpt-no-access"
# 실제 서버는 날짜가 붙은 스냅숏 이름으로 답한다. 비용 계산이 그 이름을 받는지 보려고 흉내 낸다.
SNAPSHOT_NAMES = {"gpt-4o-mini": "gpt-4o-mini-2024-07-18"}

# 요청 본문을 받아 assistant 메시지의 내용({"content": ...} 또는 {"tool_calls": [...]})을 돌려준다.
# None이면 서버의 기본 응답을 쓴다. 도구 호출 ID는 서버가 붙인다.
Reply = Callable[[dict], dict | None]


@dataclass(frozen=True)
class ChatRequest:
    path: str
    body: dict
    status: int
    response: dict


def schema_value(schema: dict):
    """JSON 스키마의 필수 항목만 채운 값."""
    if "enum" in schema:
        return schema["enum"][0]
    if "anyOf" in schema:
        return schema_value(schema["anyOf"][0])
    kind = schema.get("type")
    if kind == "object":
        properties = schema.get("properties", {})
        return {name: schema_value(properties[name]) for name in schema.get("required", [])}
    return {"string": "x", "boolean": True, "integer": 0, "number": 0.5, "array": []}.get(kind)


def tool_call(name: str, arguments: dict) -> dict:
    return {"type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}


def has_tool_result(body: dict) -> bool:
    return any(message.get("role") == "tool" for message in body["messages"])


class FakeOpenAI(ThreadingHTTPServer):
    daemon_threads = True
    # 기본값 5는 동시에 6개 넘게 들어온 연결을 끊는다. 병렬 가지가 있는 그래프가 한꺼번에 보낸다.
    request_queue_size = 256

    def __init__(self, api_key: str, reply: Reply | None = None):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.api_key = api_key
        self.reply = reply
        self.chat_requests: list[ChatRequest] = []
        self._seen_prompts: set[str] = set()
        self._numbers = itertools.count(1)
        self._lock = threading.Lock()

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}/v1"

    def start(self) -> "FakeOpenAI":
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self

    def stop(self) -> None:
        self.shutdown()
        self.server_close()

    def answer(self, path: str, body: dict) -> tuple[int, dict]:
        with self._lock:
            number = next(self._numbers)
        status, response = self._answer(body, number)
        with self._lock:
            self.chat_requests.append(ChatRequest(path, body, status, response))
        return status, response

    def _answer(self, body: dict, number: int) -> tuple[int, dict]:
        model, tools = body["model"], body.get("tools")
        if model == "gpt-6-luna" and tools and body.get("reasoning_effort") not in (None, "none"):
            # 문서: "Chat Completions supports function calling only with reasoning_effort set to none."
            return 400, _error("Function calling requires reasoning_effort 'none' on this endpoint.",
                               "reasoning_effort", "unsupported_value")

        chosen = self.reply(body) if self.reply else None
        message = {"role": "assistant", "content": None, **(chosen if chosen is not None else _default(body))}
        if message.get("tool_calls"):
            message["tool_calls"] = [{**call, "id": f"call_fake_{number}_{index}"}
                                     for index, call in enumerate(message["tool_calls"])]

        return 200, {
            "id": f"chatcmpl-fake-{number}",
            "object": "chat.completion",
            "created": 0,
            "model": SNAPSHOT_NAMES.get(model, model),
            "system_fingerprint": "fp_fake",
            "choices": [{"index": 0, "message": message,
                         "finish_reason": "tool_calls" if message.get("tool_calls") else "stop"}],
            "usage": self._usage(model, body),
        }

    def _usage(self, model: str, body: dict) -> dict:
        prompt = model + json.dumps(body["messages"], ensure_ascii=False)
        prompt_tokens = len(prompt) // 2
        details = {"cached_tokens": 0}
        if prompt_tokens >= CACHE_MINIMUM_TOKENS:
            with self._lock:
                seen = prompt in self._seen_prompts
                self._seen_prompts.add(prompt)
            if seen:
                details["cached_tokens"] = CACHE_MINIMUM_TOKENS
            else:
                details["cache_write_tokens"] = CACHE_MINIMUM_TOKENS
        return {"prompt_tokens": prompt_tokens, "completion_tokens": COMPLETION_TOKENS,
                "total_tokens": prompt_tokens + COMPLETION_TOKENS,
                "prompt_tokens_details": details, "completion_tokens_details": {"reasoning_tokens": 0}}


def _default(body: dict) -> dict:
    """앱이 기대하는 대로 행동하는 모델: 강제된 도구는 스키마대로 부르고, 도구가 있으면 한 번 쓰고 답한다."""
    tools, forced = body.get("tools"), body.get("tool_choice")
    if isinstance(forced, dict):
        name = forced["function"]["name"]
        parameters = next(t["function"]["parameters"] for t in tools if t["function"]["name"] == name)
        return {"tool_calls": [tool_call(name, schema_value(parameters))]}
    if tools and not has_tool_result(body):
        return {"tool_calls": [tool_call("calculator_tool", {"expression": "12.5 * 8"})]}
    if body.get("response_format", {}).get("type") == "json_schema":
        return {"content": json.dumps(schema_value(body["response_format"]["json_schema"]["schema"]))}
    return {"content": "확인"}


def _error(message: str, param: str | None, code: str) -> dict:
    return {"error": {"message": message, "type": "invalid_request_error", "param": param, "code": code}}


class _Handler(BaseHTTPRequestHandler):
    server: FakeOpenAI

    def log_message(self, *_args):
        pass

    def _send(self, status: int, body: dict):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _rejected_key(self) -> bool:
        key = self.headers.get("Authorization", "").removeprefix("Bearer ")
        if key == self.server.api_key:
            return False
        # 실제 서비스처럼 키의 앞뒤 일부를 메시지에 넣는다.
        self._send(401, _error(f"Incorrect API key provided: {key[:9]}****{key[-4:]}.", None, "invalid_api_key"))
        return True

    def do_GET(self):
        if self._rejected_key():
            return
        model = self.path.rsplit("/", 1)[-1]
        if model == NO_ACCESS_MODEL:
            self._send(404, _error("The model does not exist or you do not have access to it.", None,
                                   "model_not_found"))
            return
        self._send(200, {"id": model, "object": "model", "created": 0, "owned_by": "fake"})

    def do_POST(self):
        if self._rejected_key():
            return
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self._send(*self.server.answer(self.path, body))
