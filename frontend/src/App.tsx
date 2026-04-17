import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import BoardPage from './pages/BoardPage'
import TaskDetailPage from './pages/TaskDetailPage'
import AuditPage from './pages/AuditPage'
import CreateTaskPage from './pages/CreateTaskPage'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <nav className="bg-white shadow-sm">
          <div className="max-w-7xl mx-auto px-4 py-3">
            <div className="flex gap-6">
              <Link to="/" className="text-gray-700 hover:text-blue-600 font-medium">看板</Link>
              <Link to="/create" className="text-gray-700 hover:text-blue-600 font-medium">创建任务</Link>
              <Link to="/audit" className="text-gray-700 hover:text-blue-600 font-medium">审计日志</Link>
            </div>
          </div>
        </nav>

        <Routes>
          <Route path="/" element={<BoardPage />} />
          <Route path="/task/:taskId" element={<TaskDetailPage />} />
          <Route path="/audit" element={<AuditPage />} />
          <Route path="/create" element={<CreateTaskPage />} />
        </Routes>
      </div>
    </Router>
  )
}

export default App
