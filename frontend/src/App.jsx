
import { useState } from "react";
import AuthPage from "./pages/AuthPage";
import GeniePage from "./pages/GeniePage";
import { getProfile } from "./api/client";
import "./App.css";

export default function App() {
  const [token, setToken] = useState(null);
  const [profile, setProfile] = useState(null);

  async function handleLogin(authToken) {
    const user = await getProfile(authToken);

    setProfile(user);
    setToken(authToken);
  }

  function handleLogout() {
    setToken(null);
    setProfile(null);
  }

  if (!token) {
    return <AuthPage onLogin={handleLogin} />;
  }

  return (
    <GeniePage
      token={token}
      profile={profile}
      onLogout={handleLogout}
    />
  );
}
