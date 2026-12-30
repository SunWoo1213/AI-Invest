import { useEffect } from "react";
import { BrowserRouter, Route, Routes, useParams } from "react-router-dom";
import { Toaster } from "react-hot-toast";

import Header from "./components/Header";
import ChatbotLauncher from "./components/ChatbotLauncher";
import Home from "./pages/Home";
import CategoryView from "./pages/CategoryView";
import AssetDetail from "./pages/AssetDetail";
import MarketSnapshot from "./pages/MarketSnapshot";
import Login from "./pages/Login";
import Pricing from "./pages/Pricing";
import MyPage from "./pages/MyPage";
import BillingSuccess from "./pages/BillingSuccess";
import BillingCancel from "./pages/BillingCancel";
import TossBillingAuth from "./pages/TossBillingAuth";
import useAuthStore from "./store/authStore";
import useCatalogStore from "./store/catalogStore";
import useFavoriteStore from "./store/favoriteStore";
import useSubscriptionStore from "./store/subscriptionStore";
import { apiClient, authHeader } from "./utils/apiClient";

function CategoryWrapper() {
  const { type } = useParams();
  return <CategoryView key={type} categoryKey={type} />;
}

function App() {
  const token = useAuthStore((state) => state.token);
  const updateUser = useAuthStore((state) => state.updateUser);
  const fetchSubscription = useSubscriptionStore((state) => state.fetchMe);
  const clearSubscription = useSubscriptionStore((state) => state.clear);
  const canUseChatbot = useSubscriptionStore((state) => state.entitlements.can_use_chatbot);
  const syncFavorites = useFavoriteStore((state) => state.syncWithServer);
  const loadCatalog = useCatalogStore((state) => state.load);

  useEffect(() => {
    loadCatalog();
  }, [loadCatalog]);

  useEffect(() => {
    if (token) {
      fetchSubscription(token);
      syncFavorites(token);
      apiClient
        .get("/api/profile/me", { headers: authHeader(token) })
        .then((response) => {
          updateUser({
            id: response.data.id,
            email: response.data.email,
            nickname: response.data.nickname,
            nickname_confirmed: response.data.nickname_confirmed,
            profile_complete: response.data.profile_complete,
          });
        })
        .catch(() => {});
    } else {
      clearSubscription();
    }
  }, [clearSubscription, fetchSubscription, syncFavorites, token, updateUser]);

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-bg font-sans text-text">
        <div className="mx-auto flex min-h-screen max-w-screen-xl flex-col px-4 sm:px-6">
          <Header />
          <Toaster
            position="top-right"
            toastOptions={{
              duration: 3000,
              style: {
                background: "var(--surface-overlay)",
                color: "var(--text)",
                border: "1px solid var(--border)",
                borderRadius: "12px",
                boxShadow: "0 4px 12px var(--shadow-color), 0 16px 40px var(--shadow-color)",
              },
            }}
          />
          <main className="flex-1 pb-12">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/category/:type" element={<CategoryWrapper />} />
              <Route path="/market/:ticker" element={<MarketSnapshot />} />
              <Route path="/detail/:ticker" element={<AssetDetail />} />
              <Route path="/login" element={<Login />} />
              <Route path="/pricing" element={<Pricing />} />
              <Route path="/mypage" element={<MyPage />} />
              <Route path="/settings/notifications" element={<MyPage />} />
              <Route path="/billing/success" element={<BillingSuccess />} />
              <Route path="/billing/cancel" element={<BillingCancel />} />
              <Route path="/billing/toss/auth" element={<TossBillingAuth />} />
            </Routes>
          </main>
          {canUseChatbot && <ChatbotLauncher />}
        </div>
      </div>
    </BrowserRouter>
  );
}

export default App;
