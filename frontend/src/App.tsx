import React from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import KanbanBoard from './components/KanbanBoard';
import CreateTaskForm from './components/CreateTaskForm';
import AuditLogPage from './components/AuditLogPage';
import PolicyPage from './components/PolicyPage';
import './App.css';

const App: React.FC = () => {
  return (
    <Router>
      <div>
        <nav className="nav-bar">
          <NavLink to="/" className={({ isActive }) => (isActive ? 'active' : '')}>
            Board
          </NavLink>
          <NavLink to="/create" className={({ isActive }) => (isActive ? 'active' : '')}>
            Create Task
          </NavLink>
          <NavLink to="/audit" className={({ isActive }) => (isActive ? 'active' : '')}>
            Audit Logs
          </NavLink>
          <NavLink to="/policy" className={({ isActive }) => (isActive ? 'active' : '')}>
            Policy & Summary
          </NavLink>
        </nav>

        <main style={{ padding: '16px' }}>
          <Routes>
            <Route path="/" element={<KanbanBoard />} />
            <Route path="/create" element={<CreateTaskForm />} />
            <Route path="/audit" element={<AuditLogPage />} />
            <Route path="/policy" element={<PolicyPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
};

export default App;
