import { Link } from "react-router-dom";

import { buttonClass, cardClass } from "./ui/styles";

export default function Paywall({
  title = "구독이 필요한 기능입니다.",
  description = "Plus 또는 Pro 플랜에서 저장된 AI 리포트를 확인할 수 있습니다.",
  actionLabel = "요금제 보기",
  showLogin = false,
}) {
  return (
    <div className={cardClass({ variant: "overlay", className: "relative z-20 w-full max-w-md p-6 text-center" })}>
      <h3 className="text-xl font-bold text-text">{title}</h3>
      <p className="mt-3 text-sm leading-6 text-text-muted">{description}</p>
      <div className="mt-5 flex flex-wrap justify-center gap-3">
        {showLogin && (
          <Link to="/login" className={buttonClass({ size: "lg" })}>
            로그인
          </Link>
        )}
        <Link to="/pricing" className={buttonClass({ variant: "secondary", size: "lg" })}>
          {actionLabel}
        </Link>
      </div>
    </div>
  );
}
