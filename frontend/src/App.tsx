import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import BoardPage from './pages/BoardPage'
import TaskDetailPage from './pages/TaskDetailPage'
import CreateTaskPage from './pages/CreateTaskPage'
import AuditPage from './pages/AuditPage'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-brand">
            <Link to="/">Task Board</Link>
          </div>
          <div className="nav-links">
            <Link to="/">Board</Link>
            <Link to="/create">Create Task</Link>
            <Link to="/audit">Audit Logs</Link>
          </div>
        </nav>
        <main className="main-content">
          <Routes>
            <Route path="/" element={<BoardPage />} />
            <Route path="/task/:taskId" element={<TaskDetailPage />} />
            <Route path="/create" element={<CreateTaskPage />} />
            <Route path="/audit" element={<AuditPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
