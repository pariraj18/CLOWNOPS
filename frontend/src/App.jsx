import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { LandingPage } from './pages/LandingPage';
import { HostCreatePage } from './pages/HostCreatePage';
import { HostDashboardPage } from './pages/HostDashboardPage';
import { JoinGamePage } from './pages/JoinGamePage';
import { PlayerArenaPage } from './pages/PlayerArenaPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/host" element={<HostCreatePage />} />
        <Route path="/host/:roomCode" element={<HostDashboardPage />} />
        <Route path="/join" element={<JoinGamePage />} />
        <Route path="/play/:roomCode" element={<PlayerArenaPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
