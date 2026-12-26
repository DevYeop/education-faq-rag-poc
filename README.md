# 교육과정 FAQ · RAG 챗봇 실습

가상의 교육과정 운영 문서를 검색해 한국어로 답하고 출처를 보여 주는 3~4주차 실습입니다.

## 실행하기

Windows에서는 Python 3.11 이상을 설치한 뒤 **run.cmd**를 더블클릭하세요. 브라우저가 열리면 [교육과정 FAQ](http://127.0.0.1:8501)에 접속합니다. 키가 없어도 문서 발췌와 키워드 검증을 사용하는 샘플 모드가 실행됩니다.

터미널에서 직접 실행할 수도 있습니다.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
```

OpenAI 모드에서는 답변 작성과 검증에 각각 모델을 호출합니다. 서버를 시작할 PowerShell에 `OPENAI_API_KEY`를 설정한 뒤 다시 실행하세요. 모델을 바꾸려면 같은 창에서 `OPENAI_MODEL`을 설정하세요. 기본값은 `gpt-5.4-mini`입니다. 채팅에 입력한 질문과 검색된 가상 문서는 OpenAI로 전송됩니다. [OpenAI API 키 설정](https://developers.openai.com/api/docs/quickstart)

## 실습 순서

1. **과제 마감 후에도 제출할 수 있나요?**를 입력하고 답변과 출처를 펼쳐 보세요.
2. **과제 제출 수수료는 얼마인가요?**를 검증을 끈 상태와 켠 상태에서 각각 입력하세요. 두 답변의 실행 흐름을 펼쳐 어느 단계에서 판단이 달라졌는지 확인하세요.
3. 같은 질문 10개를 두 설정으로 평가하세요. 채점은 미리 지정한 답변 요소와 출처 ID를 확인합니다. 샘플 모드 점수는 실습 흐름을 보여 주는 수치입니다.

```powershell
python -B evaluate.py
python -B evaluate.py --live  # OpenAI API 키가 설정된 경우
```

비교표는 `results/eval-demo.md` 또는 `results/eval-openai.md`에 저장합니다. `results/traces.jsonl`의 실행 ID로 질문별 단계와 처리 시간을 찾을 수 있습니다. 로그에는 질문 원문, 답변 본문, API 키를 기록하지 않습니다.

## 제출 산출물

- [답변·출처·검증 화면](submission/01-answer-and-trace.png)
- [근거 부족으로 답변을 보류한 화면](submission/02-missing-evidence.png)
- [10문항 검증 전후 비교표](submission/eval-demo.md)
- [화면 두 건과 평가 20회의 실행 로그](submission/traces-demo.jsonl)

화면과 평가 결과는 API 키 없이 실행하는 샘플 모드에서 기록했습니다. 화면과 비교표의 실행 ID로 로그를 찾아 각 단계의 판단을 확인할 수 있습니다.
