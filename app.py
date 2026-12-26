import os

import streamlit as st

from rag import DEFAULT_MODEL, build_workflow, run_question

st.set_page_config(page_title="교육과정 FAQ", page_icon="📚")
st.title("교육과정 FAQ")
st.caption("가상 운영 문서 6개를 검색해 답변하고 근거를 보여 줍니다. 질문은 한 번에 하나씩 입력하세요.")

with st.sidebar:
    st.header("실행 설정")
    has_key = bool(os.getenv("OPENAI_API_KEY"))
    if has_key:
        mode = st.radio("답변 방식", ["OpenAI", "샘플"], horizontal=True)
    else:
        mode = "샘플"
    if mode == "샘플":
        st.caption("샘플 모드 · 문서 발췌와 키워드 검증으로 흐름을 체험합니다. 모델 호출은 없습니다.")
    else:
        st.caption(f"OpenAI 모델 · {os.getenv('OPENAI_MODEL', DEFAULT_MODEL)}")
    verification = st.toggle("근거 검증", value=True)
    st.markdown("**질문 예시**")
    st.markdown("- 과제 마감 후에도 제출할 수 있나요?\n- 과제 제출 수수료는 얼마인가요?")

if "messages" not in st.session_state:
    st.session_state.messages = []

stage_names = {"retrieve": "문서 검색", "generate": "답변 생성", "verify": "근거 검증"}
reason_names = {
    "matches_found": "관련 문서 검색 완료",
    "no_matches": "검색 결과 없음",
    "draft_ready": "답변 초안 작성",
    "no_supported_draft": "답변 근거 부족",
    "invalid_source_ids": "출처를 확인할 수 없음",
    "verifier_rejected": "질문에 답할 근거 부족",
    "verified": "검증 통과",
}

question = st.chat_input("교육과정 운영 문서에 관해 물어보세요", max_chars=500)
if question and question.strip():
    with st.spinner("관련 문서를 확인하고 있습니다…"):
        workflow = build_workflow("openai" if mode == "OpenAI" else "demo")
        result = run_question(workflow, question, verify=verification)
    st.session_state.messages.append((question, result))

for asked, result in st.session_state.messages:
    with st.chat_message("user"):
        st.text(asked)
    with st.chat_message("assistant"):
        st.write(result["answer"])
        if result["sources"]:
            st.markdown("**근거 문서**")
            for document in result["sources"]:
                with st.expander(document["title"]):
                    st.markdown(document["text"])
        with st.expander("실행 흐름"):
            st.caption(f"실행 ID {result['run_id']} · {result['trace'][0]['model']} · {result['elapsed_ms']:.2f} ms")
            st.table([
                {
                    "단계": stage_names[event["stage"]],
                    "결과": reason_names.get(event["reason"], "모델 응답 오류"),
                    "소요 시간(ms)": event["elapsed_ms"],
                    "문서 ID": ", ".join(event["source_ids"] or event["retrieved_ids"]),
                }
                for event in result["trace"]
            ])
