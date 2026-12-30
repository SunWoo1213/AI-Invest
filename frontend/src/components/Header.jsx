import { Link, NavLink } from "react-router-dom";

import useAuthStore from "../store/authStore";
import useCatalogStore from "../store/catalogStore";
import useSubscriptionStore from "../store/subscriptionStore";
import PlanBadge from "./PlanBadge";
import ThemeSwitch from "./ThemeSwitch";
import Badge from "./ui/Badge";
import Button from "./ui/Button";
import { buttonClass } from "./ui/styles";

export default function Header() {
  const { token, user, logout } = useAuthStore();
  const { tier, isLoading } = useSubscriptionStore();

  const groups = useCatalogStore((state) => state.groups);

  const navItems = [
    { name: "홈", path: "/" },
    ...groups.filter((group) => group.menu).map((group) => ({ name: group.menu, path: `/category/${group.key}` })),
    { name: "요금제", path: "/pricing" },
  ];

  return (
    <header className="flex flex-col gap-3 border-b border-border py-4 md:flex-row md:items-center md:justify-between">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:gap-8">
        <Link to="/" className="self-start text-xl font-extrabold tracking-tight text-text">
          AI <span className="text-accent">Invest</span>
        </Link>
        <nav className="-mx-2 flex flex-wrap gap-x-1 gap-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.name}
              to={item.path}
              className={({ isActive }) =>
                `rounded-lg px-2 py-1 text-[15px] font-semibold transition-colors ${
                  isActive ? "text-accent" : "text-text-muted hover:text-text"
                }`
              }
            >
              {item.name}
            </NavLink>
          ))}
        </nav>
      </div>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        {token ? (
          <>
            <PlanBadge tier={tier} isLoading={isLoading} />
            <Link to="/mypage" className="text-sm font-semibold text-text hover:text-link">
              {user?.nickname || "마이페이지"}
              {!user?.nickname_confirmed && (
                <Badge tone="warning" className="ml-2">
                  설정 필요
                </Badge>
              )}
            </Link>
            <Button variant="secondary" size="sm" onClick={logout}>
              로그아웃
            </Button>
          </>
        ) : (
          <Link to="/login" className={buttonClass({ size: "sm" })}>
            로그인
          </Link>
        )}
        <ThemeSwitch />
      </div>
    </header>
  );
}
