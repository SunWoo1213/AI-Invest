"""테스트용 가짜 OpenAI 서버가 약속하는 것. 이 약속이 깨지면 그 서버로 돌린 테스트의 결론이 틀린다."""
import json
import threading
import urllib.error
import urllib.request

import pytest
from fake_openai_server import FakeOpenAI, tool_call

KEY = "sk-test-FAKESERVER1234567890abcd"


@pytest.fixture
def server():
    server = FakeOpenAI(KEY).start()
    yield server
    server.stop()


def _post(server: FakeOpenAI, body: dict, key: str = KEY) -> dict:
    request = urllib.request.Request(
        f"{server.base_url}/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    # 개발자 셸의 프록시 설정을 타지 않고 곧장 보낸다.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=5) as response:
        return json.loads(response.read())


TOOLS = [{"type": "function", "function": {"name": "calculator_tool", "parameters": {"type": "object"}}}]


def test_listens_only_on_the_loopback_address(server):
    assert server.server_address[0] == "127.0.0.1"
    assert server.base_url.startswith("http://127.0.0.1:")


def test_every_response_and_tool_call_gets_its_own_id(server):
    body = {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": "계산"}], "tools": TOOLS}

    first, second = _post(server, body), _post(server, body)

    assert first["id"] != second["id"]
    first_call = first["choices"][0]["message"]["tool_calls"][0]["id"]
    second_call = second["choices"][0]["message"]["tool_calls"][0]["id"]
    assert first_call != second_call


def test_tool_calls_from_a_reply_hook_get_ids_too():
    server = FakeOpenAI(KEY, reply=lambda _body: {"tool_calls": [tool_call("a", {}), tool_call("b", {})]}).start()
    try:
        message = _post(server, {"model": "m", "messages": [{"role": "user", "content": "x"}]})["choices"][0]["message"]
    finally:
        server.stop()

    ids = [call["id"] for call in message["tool_calls"]]
    assert len(set(ids)) == 2


def test_each_request_is_recorded_with_the_usage_it_was_given(server):
    short = {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": "짧게"}]}
    long = {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": "길게 " * 50}]}

    responses = [_post(server, short), _post(server, long)]

    assert [request.body for request in server.chat_requests] == [short, long]
    assert [request.response for request in server.chat_requests] == responses
    assert [request.path for request in server.chat_requests] == ["/v1/chat/completions"] * 2
    usages = [response["usage"] for response in responses]
    assert usages[0]["prompt_tokens"] < usages[1]["prompt_tokens"]


def test_a_wrong_key_is_rejected_and_not_recorded(server):
    with pytest.raises(urllib.error.HTTPError) as rejected:
        _post(server, {"model": "gpt-4o-mini", "messages": []}, key="sk-test-WRONG0000000000wxyz")

    assert rejected.value.code == 401
    assert server.chat_requests == []



def test_a_burst_of_simultaneous_requests_is_answered_in_full(server):
    # 병렬 가지가 있는 그래프는 요청을 한꺼번에 보낸다. 대기열이 작으면 서버가 연결을 끊는다.
    count = 50
    start = threading.Barrier(count)
    responses, failures = [], []
    lock = threading.Lock()

    def send(index):
        body = {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": f"질문 {index}"}], "tools": TOOLS}
        start.wait()
        try:
            response = _post(server, body)
        except OSError as error:
            with lock:
                failures.append(repr(error))
            return
        with lock:
            responses.append(response)

    threads = [threading.Thread(target=send, args=(index,)) for index in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert failures == []
    assert len({response["id"] for response in responses}) == count
    tool_call_ids = {response["choices"][0]["message"]["tool_calls"][0]["id"] for response in responses}
    assert len(tool_call_ids) == count
    assert sorted(request.response["id"] for request in server.chat_requests) == sorted(
        response["id"] for response in responses
    )
