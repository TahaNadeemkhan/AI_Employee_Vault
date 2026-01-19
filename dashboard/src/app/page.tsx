'use client';

import React, { useEffect, useState } from 'react';
import { 
  LayoutDashboard, 
  CheckCircle, 
  AlertCircle, 
  DollarSign, 
  FileText, 
  RefreshCw 
} from 'lucide-react';

interface Stats {
  inbox: number;
  needsAction: number;
  pendingApproval: number;
  done: number;
  revenue: number;
}

interface Task {
  filename: string;
  content: string;
  created: string;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const statsRes = await fetch('/api/stats');
      const statsData = await statsRes.json();
      setStats(statsData);

      const tasksRes = await fetch('/api/tasks');
      const tasksData = await tasksRes.json();
      setTasks(tasksData);
    } catch (error) {
      console.error("Failed to fetch data", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000); // Auto-refresh every 5s
    return () => clearInterval(interval);
  }, []);

  const handleApprove = async (filename: string) => {
    await fetch('/api/approve', {
      method: 'POST',
      body: JSON.stringify({ filename }),
    });
    fetchData(); // Refresh immediately
  };

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 shadow-sm z-10">
        <div className="p-6 flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold">
            AI
          </div>
          <span className="text-xl font-bold tracking-tight">Employee OS</span>
        </div>
        
        <nav className="mt-6 px-4 space-y-1">
          <NavItem icon={<LayoutDashboard size={20} />} label="Overview" active />
          <NavItem icon={<AlertCircle size={20} />} label="Approvals" badge={stats?.pendingApproval} />
          <NavItem icon={<CheckCircle size={20} />} label="Completed" />
          <NavItem icon={<DollarSign size={20} />} label="Finances" />
        </nav>
      </aside>

      {/* Main Content */}
      <main className="ml-64 p-8">
        <header className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-2xl font-bold">Dashboard</h1>
            <p className="text-gray-500">Welcome back, Boss. Here's what's happening.</p>
          </div>
          <button 
            onClick={fetchData}
            className={`p-2 rounded-full bg-white border hover:bg-gray-50 transition-all ${loading ? 'animate-spin' : ''}`}
          >
            <RefreshCw size={20} />
          </button>
        </header>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatCard 
            title="Total Revenue" 
            value={`$${stats?.revenue.toLocaleString() || '0'}`} 
            icon={<DollarSign className="text-green-600" />} 
            trend="+12% this month"
          />
          <StatCard 
            title="Pending Approval" 
            value={stats?.pendingApproval || 0} 
            icon={<AlertCircle className="text-amber-600" />} 
            color="amber"
          />
          <StatCard 
            title="Inbox" 
            value={stats?.inbox || 0} 
            icon={<FileText className="text-blue-600" />} 
          />
          <StatCard 
            title="Tasks Completed" 
            value={stats?.done || 0} 
            icon={<CheckCircle className="text-purple-600" />} 
          />
        </div>

        {/* Approval Feed */}
        <section>
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <AlertCircle size={20} className="text-amber-600" />
            Requires Your Attention
          </h2>

          <div className="space-y-4">
            {tasks.length === 0 ? (
              <div className="bg-white p-8 rounded-xl border border-gray-200 text-center text-gray-500">
                <CheckCircle size={48} className="mx-auto mb-3 text-green-100" />
                <p>All caught up! No pending approvals.</p>
              </div>
            ) : (
              tasks.map((task) => (
                <div key={task.filename} className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="font-semibold text-lg text-gray-900">{task.filename}</h3>
                      <p className="text-sm text-gray-500">{new Date(task.created).toLocaleString()}</p>
                    </div>
                    <span className="bg-amber-100 text-amber-800 text-xs px-3 py-1 rounded-full font-medium">
                      Waiting
                    </span>
                  </div>
                  
                  <div className="bg-gray-50 p-4 rounded-lg mb-4 text-sm font-mono text-gray-700 whitespace-pre-wrap max-h-40 overflow-y-auto">
                    {task.content}
                  </div>

                  <div className="flex gap-3 justify-end">
                    <button className="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-900">
                      View Details
                    </button>
                    <button 
                      onClick={() => handleApprove(task.filename)}
                      className="px-4 py-2 text-sm font-medium bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2"
                    >
                      <CheckCircle size={16} />
                      Approve Action
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

// Components for cleanliness
function NavItem({ icon, label, active, badge }: { icon: React.ReactNode, label: string, active?: boolean, badge?: number }) {
  return (
    <div className={`flex items-center justify-between px-3 py-2 rounded-lg cursor-pointer transition-colors ${active ? 'bg-gray-100 text-blue-600' : 'text-gray-600 hover:bg-gray-50'}`}>
      <div className="flex items-center gap-3">
        {icon}
        <span className="font-medium">{label}</span>
      </div>
      {badge ? (
        <span className="bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">{badge}</span>
      ) : null}
    </div>
  );
}

function StatCard({ title, value, icon, trend, color }: { title: string, value: string | number, icon: React.ReactNode, trend?: string, color?: string }) {
  return (
    <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
      <div className="flex justify-between items-start mb-4">
        <div>
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <h3 className="text-3xl font-bold mt-1">{value}</h3>
        </div>
        <div className={`p-2 rounded-lg ${color === 'amber' ? 'bg-amber-50' : 'bg-gray-50'}`}>
          {icon}
        </div>
      </div>
      {trend && (
        <p className="text-xs font-medium text-green-600 flex items-center gap-1">
          {trend}
        </p>
      )}
    </div>
  );
}