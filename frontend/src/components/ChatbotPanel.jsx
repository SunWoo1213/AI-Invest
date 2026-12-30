import { useEffect, useRef, useState } from "react";
import { Loader2, RotateCcw, Send, Trash2, X } from "lucide-react";

import useChatStore from "../store/chatStore";
import ChatMessageList from "./ChatMessageList";
import Button from "./ui/Button";
import Notice from "./ui/Notice";
import { buttonClass, inputClass } from "./ui/styles";

const SUGGESTIONS = ["삼성전자 보고서 보여줘", "오늘 환율 어디서 봐?", "한국 주식 TOP10 보여줘", "댓글은 어떻게 남겨?"];

export default function ChatbotPanel({ chatContext, token, onClose, onAction }) {
  const [input, setInput] = useState("");
  const scrollRef = useRef(null);
  const { messages, isSending, error, sendMessage, retryLast, clear } = useChatStore();

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isSending, error]);

  const submitMessage = async (value = input) => {
    const text = value.trim();
    if (!text) return;
    setInput("");
    await sendMessage(text, chatContext, token);
  };

  return (
    <section className="fixed inset-x-3 bottom-24 z-50 flex max-h-[78vh] flex-col overflow-hidden rounded-2xl border border-border bg-surface shadow-overlay sm:inset-x-auto sm:right-6 sm:w-[400px]">
      <header className="flex items-center justify-between border-b border-border px-4 py-3">
        <div>
          <h2 className="text-sm font-bold text-text">Project Finance 챗봇</h2>
          <p className="text-xs text-text-muted">금융 데이터와 앱 이동을 도와드립니다.</p>
        </div>
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={clear}
            className={buttonClass({ variant: "ghost", size: "icon" })}
            title="대화 지우기"
          >
            <Trash2 size={17} />
          </button>
          <button
            type="button"
            onClick={onClose}
            className={buttonClass({ variant: "ghost", size: "icon" })}
            title="닫기"
          >
            <X size={18} />
          </button>
        </div>
      </header>

      <div ref={scrollRef} className="min-h-0 flex-1 overflow-y-auto px-4 py-4">
        <ChatMessageList messages={messages} onAction={onAction} />

        {messages.length <= 1 && (
          <div className="mt-4 grid gap-2">
            {SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion}
                type="button"
                onClick={() => submitMessage(suggestion)}
                className="rounded-lg border border-border bg-surface-inset px-3 py-2 text-left text-xs text-text-muted transition-colors hover:border-accent hover:text-text"
              >
                {suggestion}
              </button>
            ))}
          </div>
        )}

        {isSending && (
          <div className="mt-3 inline-flex items-center gap-2 rounded-full border border-border bg-surface-inset px-3 py-2 text-xs text-text-muted">
            <Loader2 size={14} className="animate-spin" />
            답변을 준비하는 중입니다.
          </div>
        )}

        {error && (
          <Notice tone="danger" className="mt-3">
            <p>{typeof error === "string" ? error : "응답을 불러오지 못했습니다. 다시 시도해주세요."}</p>
            <Button variant="danger" size="sm" onClick={retryLast} disabled={isSending} className="mt-2">
              <RotateCcw size={14} />
              다시 시도
            </Button>
          </Notice>
        )}
      </div>

      <form
        onSubmit={(event) => {
          event.preventDefault();
          submitMessage();
        }}
        className="border-t border-border bg-surface p-3"
      >
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="예: SK하이닉스 리포트 보여줘"
            disabled={isSending}
            className={inputClass({ className: "flex-1" })}
          />
          <Button type="submit" size="icon" disabled={isSending || !input.trim()} title="보내기">
            {isSending ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
          </Button>
        </div>
      </form>
    </section>
  );
}
