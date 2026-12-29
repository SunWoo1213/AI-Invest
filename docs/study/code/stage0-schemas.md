# experiments/stage0/schemas.py — 모델에게 받을 답의 모양

## 1. 한 줄 요약

모델이 돌려줄 JSON의 모양(주장 목록, 글, 번호 없는 글, 판정)을 Pydantic 클래스로 적는다. 이 파일이 없으면 모델에게 "이 모양으로 답하라"고 줄 스키마도, 받은 답이 그 모양인지 검사할 방법도 없다.

## 2. 생긴 계기

설계 3.2(주장 목록)와 3.3(글)의 표를 코드로 옮긴 것이다. 같은 스키마를 OpenAI와 Anthropic에 모두 준다(설계 1절 4번).

## 3. 구성 요소

### `Strict` (6–7줄)

```python
class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")
```

- **무엇**: 다른 클래스가 물려받는 바탕이다. `extra="forbid"`는 "정해지지 않은 키가 오면 거절하라"는 뜻이다.
- **왜**: 두 회사 모두 스키마에 `additionalProperties: false`를 요구한다(설계 1절). Pydantic은 `extra="forbid"`이면 스키마를 만들 때 이것을 넣는다. 확인해 보려면:

```python
>>> Verdict.model_json_schema()["additionalProperties"]
False
>>> Verdict.model_json_schema()["required"]
['J1', 'J2', 'J3', 'J4', 'J5']
```

- 기본값이 없는 항목은 모두 `required`에 들어간다. OpenAI의 `strict` 모드는 모든 항목이 필수여야 한다.

### `Claim`, `ClaimList` (10–21줄)

- `Literal["fact", "interpretation"]`은 "이 두 글자열 가운데 하나만"이라는 뜻이다. 스키마에서는 `enum`이 된다.
- 개수(4~10개)는 스키마에 넣지 않았다. Anthropic의 스키마는 `minItems`를 0과 1만 받는다(설계 1절). 개수는 `checks.py`가 센다.

### `Sentence`, `Section`, `Text` (27–38줄)

글 하나 = 칸(`Section`)의 목록, 칸 하나 = 문장(`Sentence`)의 목록, 문장 하나 = 글자와 그 문장이 옮긴 주장 번호들. 예:

```json
{"sections": [{"key": "one_line", "sentences": [{"text": "{F1}으로 마쳤습니다.", "claims": ["C1"]}]}]}
```

### `PlainSection`, `PlainText` (41–47줄)

설계 3.5의 "견줄 짝"용이다. 같은 글을 **주장 번호 없이** 쓰게 한다. 문장이 글자열뿐이다.

### `Verdict` (53–58줄)

편집장의 답. 기준 다섯마다 `"pass"`나 `"fail"`. 이유 칸은 없다(설계 3.5 "이유 없이 통과·탈락만").

### `ENUM_VALUES` (61–72줄)

- **무엇**: 고르기 항목의 이름과 허용 값.
- **왜**: Haiku 5.5는 `"Caution"`처럼 대소문자를 바꿔 답할 수 있다(설계 1절). `callers.fix_enum_case`가 이 표를 보고 소문자로 맞춘 뒤 검증한다.
- **함정**: 위 클래스의 `Literal`과 같은 값을 두 번 적었다. 한쪽만 고치면 어긋난다. `tests/test_callers.py`의 `test_enum_values_match_the_schema`가 둘이 같은지 본다.
- **버린 대안**: `typing.get_args`로 클래스에서 뽑아 만들기. 줄은 줄지만 처음 읽는 사람이 무엇이 들어 있는지 바로 볼 수 없다. 대신 테스트로 어긋남을 막았다.

### `plain_to_text` (75–79줄)

번호 없는 글을 번호 칸이 빈 `Text`로 바꾼다. 그러면 그리기(`render.render_text`)와 세기(`checks.count_text`)를 한 벌만 두고 같이 쓸 수 있다.

## 4. 쓰는 곳

`tables.py`(파일 읽기), `callers.py`(검증), `plan.py`(`ANSWER_SHAPES`: 일마다 받을 모양), `run.py`(스키마를 만들어 보낸다).

## 5. 바뀐 역사

- 브랜치 `feat/stage0-small-test-script`의 첫 커밋에서 만들었다. 스키마를 감싸는 한 줄짜리 함수가 있었는데 `Model.model_json_schema()`를 그대로 부르는 것과 같아서 지웠다.

## 6. 알려진 한계

- 실제 모델이 이 스키마를 받는지는 확인하지 못했다(키가 필요하다). 설계 8절의 검토자가 두 SDK의 스키마 변환에 넣어 고칠 것 없이 통과하는 것은 확인했다.

## 7. 고칠 때 볼 것

- 고르기 값을 바꾸면 `ENUM_VALUES`도 함께 바꾼다(테스트가 알려 준다).
- 항목에 기본값을 주면 `required`에서 빠지고 OpenAI `strict` 모드에서 거절될 수 있다.

## 8. 검수할 때 볼 것

- 스키마가 표현할 수 없는 규칙(개수, 순서)은 코드의 어디에서 검사하는가?
- 같은 값이 두 곳에 있으면 어긋남을 무엇이 잡는가?

## 9. 스스로 답해 볼 질문

1. `extra="forbid"`를 지우면 스키마에서 무엇이 바뀌는가?
2. 주장 개수를 스키마의 `minItems: 4`로 막지 않은 까닭은?
