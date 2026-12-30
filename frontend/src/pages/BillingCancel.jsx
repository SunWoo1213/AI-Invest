import { useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";

import useAuthStore from "../store/authStore";
import useSubscriptionStore from "../store/subscriptionStore";
import Card from "../components/ui/Card";
import Notice from "../components/ui/Notice";
import { PAGE_TITLE, buttonClass, cardClass } from "../components/ui/styles";

export default function BillingCancel() {
  const { token } = useAuthStore();
  const { fetchMe, tier, status, isLoading } = useSubscriptionStore();
  const [searchParams] = useSearchParams();
  const failCode = searchParams.get("code");
  const failMessage = searchParams.get("message");

  useEffect(() => {
    if (token) {
      fetchMe(token);
    }
  }, [fetchMe, token]);

  return (
    <div className="mx-auto max-w-2xl py-12 text-center sm:py-16">
      <Card className="p-6 sm:p-8">
        <h1 className={PAGE_TITLE}>결제가 중단되었습니다</h1>
        <p className="mt-4 text-sm leading-6 text-text-muted">
          결제가 완료되지 않았거나 사용자가 결제 화면을 닫았습니다. 현재 구독 권한은 변경되지 않습니다.
        </p>
        {(failCode || failMessage) && (
          <Notice tone="warning" className="mt-5 break-words">
            {[failCode, failMessage].filter(Boolean).join(" / ")}
          </Notice>
        )}
        <div className={cardClass({ variant: "inset", className: "mt-5 p-4 text-sm text-text" })}>
          {isLoading ? "현재 구독 상태를 확인하고 있습니다..." : `현재 상태: ${tier} / ${status}`}
        </div>
        <div className="mt-6 flex flex-wrap justify-center gap-3">
          <Link
            to="/pricing"
            className={buttonClass({ size: "lg" })}
          >
            요금제 다시 보기
          </Link>
          <Link
            to="/"
            className={buttonClass({ variant: "secondary", size: "lg" })}
          >
            홈으로 이동
          </Link>
        </div>
      </Card>
    </div>
  );
}
