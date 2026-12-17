import { useState } from "react";

import Sidebar from "./components/layout/Sidebar";
import Topbar from "./components/layout/Topbar";

import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Chat from "./pages/Chat";
import Bookings from "./pages/Bookings";

import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  return (
    <div className="app-layout">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />

      <main className="main-area">
        <Topbar activePage={activePage} />

        {activePage === "Dashboard" && (
          <Dashboard setActivePage={setActivePage} />
        )}

        {activePage === "Documents" && <Documents />}

        {activePage === "AI Assistant" && <Chat />}

        {activePage === "Bookings" && <Bookings />}
      </main>
    </div>
  );
}

export default App;
