import ChatActionCard from "./ChatActionCard";

export default function ChatMessageList({ messages, onAction }) {
  return (
    <div className="flex flex-col gap-3">
      {messages.map((message) => {
        const isUser = message.role === "user";
        return (
          <div key={message.id} className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[88%] rounded-2xl px-3 py-2 text-sm leading-6 ${
                isUser
                  ? "rounded-br-md bg-accent text-on-accent"
                  : "rounded-bl-md border border-border bg-surface-raised text-text"
              }`}
            >
              <p className="whitespace-pre-wrap">{message.content}</p>

              {!isUser && message.cards?.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-2">
                  {message.cards.slice(0, 4).map((card) => (
                    <span
                      key={`${card.type}-${card.ticker || card.route || card.name}`}
                      className="rounded-full border border-border bg-surface-overlay px-2.5 py-1 text-xs text-text-muted"
                    >
                      {card.name || card.ticker || card.category}
                    </span>
                  ))}
                </div>
              )}

              {!isUser && message.actions?.length > 0 && (
                <div className="mt-3 space-y-2">
                  {message.actions.map((action, index) => (
                    <ChatActionCard key={`${action.label}-${index}`} action={action} onAction={onAction} />
                  ))}
                </div>
              )}

              {!isUser && message.disclaimer && <p className="mt-3 text-[11px] leading-5 text-text-muted">{message.disclaimer}</p>}
            </div>
          </div>
        );
      })}
    </div>
  );
}
