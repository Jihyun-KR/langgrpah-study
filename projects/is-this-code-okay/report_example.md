# 이 코드, 괜찮을까? — payment_app.py

## 🛑 배포 전에 꼭 고쳐야 할 문제가 있어요

🔴 지금 당장 4개 · 🟡 이번 달 안에 4개 · 🟢 여유 있을 때 2개

## 🔴 지금 당장
_배포 전에 고치세요. 그대로 두면 돈이나 데이터를 잃을 수 있어요._

### 결제와 AI 서비스의 비밀 열쇠가 코드에 그대로 적혀 있어요
`보안` `심각도 10/10`

집 열쇠를 현관문에 꽂아둔 채 외출한 것과 같아요. 코드가 한 번이라도 밖에 보이면 누군가 내 카드로 결제하거나 AI 요금을 마음껏 쓸 수 있어요.

> 💬 **이렇게 요청해보세요:** 코드에 적힌 Stripe 키와 Anthropic 키를 환경변수(.env)로 옮겨주세요. 이미 노출된 키는 각 서비스 대시보드에서 바로 재발급해주세요.

<details><summary>개발자용 상세</summary>

**Hardcoded secret keys (Stripe live key, Anthropic API key)**  
근거: `STRIPE_API_KEY = "sk_live_..." / anthropic.Anthropic(api_key="sk-ant-...")`  
비밀 키가 소스코드에 하드코딩되어 저장소가 공개되거나 유출되면 즉시 악용될 수 있다.
</details>

### 누구나 결제를 일으키고, 남의 주문을 볼 수 있어요
`보안` `심각도 9/10`

가게 금고에 잠금장치 없이 '누구나 여세요'라고 써 붙인 것과 같아요. 로그인 확인 없이 결제와 주문 조회가 열려 있어요.

> 💬 **이렇게 요청해보세요:** /charge와 /orders에 로그인한 본인만 접근할 수 있도록 인증을 붙여주세요. 주문 조회는 이메일 대신 로그인한 사용자 기준으로 해주세요.

<details><summary>개발자용 상세</summary>

**No authentication on /charge and /orders**  
근거: `@app.route("/charge", methods=["POST"])`  
누구나 결제 요청을 보내거나 이메일만 알면 타인의 주문 내역을 조회할 수 있다.
</details>

### 손님 정보를 몰래 꺼내볼 수 있는 구멍이 있어요
`보안` `심각도 9/10`

주문서 칸에 이름 대신 '창고 열쇠 주세요'라고 적었더니 직원이 그대로 열쇠를 건네주는 상황이에요. 입력창에 특수한 문장을 넣으면 다른 사람의 주문이나 데이터베이스 전체를 볼 수 있어요(SQL 인젝션).

> 💬 **이렇게 요청해보세요:** /orders와 /report의 SQL을 f-string 대신 파라미터 바인딩(? 자리표시자) 방식으로 바꿔주세요.

<details><summary>개발자용 상세</summary>

**SQL injection in /orders and /report**  
근거: `f"SELECT * FROM orders WHERE email = '{email}'"`  
사용자 입력을 f-string으로 쿼리에 직접 삽입한다. 파라미터 바인딩이 필요하다.
</details>

### 질문 하나마다 가장 비싼 AI를 부르고 있어요
`비용` `심각도 8/10`

동네 심부름마다 고급 리무진을 부르는 것과 같아요. 사용량 제한도 없어서, 누가 장난으로 계속 요청하면 하룻밤에 요금 폭탄을 맞을 수 있어요.

> 💬 **이렇게 요청해보세요:** /recommend에 더 가벼운 모델을 쓰고, 같은 질문은 캐시로 재사용하고, 사용자별 호출 횟수 제한을 걸어주세요. API 콘솔에서 월 사용 한도도 설정해주세요.

<details><summary>개발자용 상세</summary>

**Most expensive model called on every request without cache or rate limit**  
근거: `model="claude-opus-4-1" in /recommend`  
요청마다 최상위 모델을 호출하고 캐시·사용량 제한이 없어, 트래픽이나 악의적 반복 호출 시 비용이 급증한다.
</details>


## 🟡 이번 달 안에
_사용자가 늘어나면 문제가 될 수 있어요._

### 손님이 늘수록 리포트 화면이 점점 느려지는 구조예요
`확장성` `심각도 7/10`

장보기 목록을 한 번에 사지 않고 물건 하나 살 때마다 마트에 다시 가는 것과 같아요. 회원이 1만 명이면 데이터베이스에 1만 번 다녀와요.

> 💬 **이렇게 요청해보세요:** /report의 반복문 쿼리를 JOIN 한 번으로 합쳐주세요.

<details><summary>개발자용 상세</summary>

**N+1 queries in /report**  
근거: `for u in users: conn.execute(... user_id = {u[0]})`  
사용자 수만큼 쿼리가 실행되어 사용자가 늘수록 응답이 선형으로 느려진다. JOIN 한 번으로 대체 가능.
</details>

### 오류가 나면 가게 뒷방이 훤히 보이는 설정이 켜져 있어요
`보안` `심각도 6/10`

공사 중 표지판을 그대로 둔 채 영업하는 것과 같아요. 오류 화면에 내부 코드가 노출돼서 공격의 힌트가 될 수 있어요.

> 💬 **이렇게 요청해보세요:** 운영 서버에서는 debug=False로 실행하고, 환경변수로 개발/운영 설정을 나눠주세요.

<details><summary>개발자용 상세</summary>

**Flask debug mode enabled**  
근거: `app.run(debug=True)`  
디버그 모드는 오류 시 내부 코드와 콘솔을 노출하므로 운영 환경에서 꺼야 한다.
</details>

### 데이터베이스 문을 열고 닫지 않아요
`확장성` `심각도 6/10`

손님이 나갈 때마다 문을 활짝 열어두는 가게 같아요. 처음엔 괜찮지만 손님이 많아지면 문이 막혀 서비스가 멈출 수 있어요.

> 💬 **이렇게 요청해보세요:** DB 연결을 with 문으로 감싸 자동으로 닫히게 하거나, 커넥션 풀을 써주세요.

<details><summary>개발자용 상세</summary>

**DB connection opened per request and never closed**  
근거: `conn = sqlite3.connect("shop.db")`  
연결을 닫지 않아 트래픽이 늘면 파일 핸들/락 문제가 생긴다. 컨텍스트 매니저나 커넥션 풀이 필요하다.
</details>

### AI 답변 길이 한도를 너무 넉넉하게 잡았어요
`비용` `심각도 5/10`

커피 한 잔 주문에 1리터 컵을 준비해두는 것과 같아요. 답이 길어질수록 요금이 늘어요.

> 💬 **이렇게 요청해보세요:** 추천 답변에 맞게 max_tokens를 500 정도로 줄여주세요.

<details><summary>개발자용 상세</summary>

**max_tokens set to 8000 for short recommendations**  
근거: `max_tokens=8000`  
추천 응답에 비해 출력 상한이 과도하게 커서 불필요한 토큰 과금 가능성이 있다.
</details>


## 🟢 여유 있을 때
_급하진 않지만, 고쳐두면 나중에 편해요._

### 외부 서비스가 잠깐 멈추면 우리 서비스도 같이 멈춰요
`유지보수` `심각도 5/10`

거래처 배달이 늦으면 가게 문을 아예 닫아버리는 것과 같아요. 무엇 때문에 실패했는지 기록도 남지 않아요.

> 💬 **이렇게 요청해보세요:** 결제와 AI 호출 부분에 예외 처리와 로그를 추가하고, 실패하면 사용자에게 안내 메시지를 보여주세요.

<details><summary>개발자용 상세</summary>

**No error handling for external API calls**  
근거: `requests.post(...) / client.messages.create(...)`  
외부 호출 실패 시 예외가 그대로 터져 사용자에게 500 오류가 나고 원인 추적이 어렵다.
</details>

### 설정값이 코드 곳곳에 박혀 있어요
`유지보수` `심각도 3/10`

메뉴판 가격을 벽에 페인트로 칠해둔 것과 같아요. 바꾸려면 벽을 다시 칠해야 해요.

> 💬 **이렇게 요청해보세요:** 모델 이름, DB 경로 같은 설정을 config 파일이나 환경변수로 모아주세요.

<details><summary>개발자용 상세</summary>

**Config values hardcoded (model name, DB path)**  
근거: `"claude-opus-4-1", "shop.db"`  
설정값이 코드에 박혀 있어 환경별로 바꾸려면 코드를 수정해야 한다.
</details>
