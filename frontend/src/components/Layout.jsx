import React, { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  HiOutlineChartBarSquare,
  HiOutlineChatBubbleLeftRight,
  HiOutlineLightBulb,
  HiOutlineDocumentText,
  HiOutlineSun,
  HiOutlineMoon,
  HiOutlineBars3,
  HiOutlineXMark,
} from 'react-icons/hi2';
import useThemeStore from '../store/themeStore';

const navItems = [
  { path: '/', label: 'Dashboard', icon: HiOutlineChartBarSquare },
  { path: '/chat', label: 'Chat', icon: HiOutlineChatBubbleLeftRight },
  { path: '/insights', label: 'Insights', icon: HiOutlineLightBulb },
  { path: '/reports', label: 'Reports', icon: HiOutlineDocumentText },
];

export default function Layout({ children }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { isDark, toggleTheme } = useThemeStore();
  const location = useLocation();

  return (
    <div className={isDark ? 'dark' : ''}>
      <div className="flex h-screen bg-dark-950 text-dark-100 overflow-hidden">
        {/* Sidebar */}
        <aside
          className={`fixed inset-y-0 left-0 z-50 w-64 glass border-r border-dark-700/50 transform transition-transform duration-300 lg:relative lg:translate-x-0 ${
            sidebarOpen ? 'translate-x-0' : '-translate-x-full'
          }`}
        >
          <div className="flex flex-col h-full">
            {/* Logo */}
            <div className="flex items-center gap-3 px-6 py-5 border-b border-dark-700/50">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-purple-600 flex items-center justify-center shadow-lg shadow-primary-500/25">
                <span className="text-white font-bold text-lg">D</span>
              </div>
              <div>
                <h1 className="text-sm font-bold text-white leading-tight">Delivery Insight</h1>
                <p className="text-xs text-dark-400">AI Agent System</p>
              </div>
              <button
                className="ml-auto lg:hidden text-dark-400 hover:text-white"
                onClick={() => setSidebarOpen(false)}
              >
                <HiOutlineXMark className="w-5 h-5" />
              </button>
            </div>

            {/* Navigation */}
            <nav className="flex-1 px-3 py-4 space-y-1">
              {navItems.map((item) => {
                const isActive = location.pathname === item.path;
                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    onClick={() => setSidebarOpen(false)}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 ${
                      isActive
                        ? 'bg-primary-500/15 text-primary-400 shadow-sm'
                        : 'text-dark-400 hover:text-white hover:bg-dark-700/50'
                    }`}
                  >
                    <item.icon className={`w-5 h-5 ${isActive ? 'text-primary-400' : ''}`} />
                    {item.label}
                    {isActive && (
                      <motion.div
                        layoutId="activeTab"
                        className="ml-auto w-1.5 h-1.5 rounded-full bg-primary-400"
                      />
                    )}
                  </NavLink>
                );
              })}
            </nav>

            {/* Footer */}
            <div className="px-4 py-4 border-t border-dark-700/50">
              <button
                onClick={toggleTheme}
                className="flex items-center gap-2 w-full px-3 py-2 rounded-lg text-sm text-dark-400 hover:text-white hover:bg-dark-700/50 transition-colors"
              >
                {isDark ? <HiOutlineSun className="w-5 h-5" /> : <HiOutlineMoon className="w-5 h-5" />}
                {isDark ? 'Light Mode' : 'Dark Mode'}
              </button>
              <div className="mt-3 px-3">
                <p className="text-xs text-dark-500">Powered by Groq + LangChain</p>
                <p className="text-xs text-dark-600">v1.0.0</p>
              </div>
            </div>
          </div>
        </aside>

        {/* Overlay */}
        {sidebarOpen && (
          <div
            className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Main Content */}
        <main className="flex-1 flex flex-col overflow-hidden">
          {/* Top Bar */}
          <header className="flex items-center justify-between px-6 py-3 border-b border-dark-700/50 glass">
            <button
              className="lg:hidden text-dark-400 hover:text-white"
              onClick={() => setSidebarOpen(true)}
            >
              <HiOutlineBars3 className="w-6 h-6" />
            </button>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-xs text-dark-400">System Online</span>
            </div>
            <div className="flex items-center gap-3">
              <select
                className="bg-dark-800 border border-dark-600 rounded-lg px-3 py-1.5 text-sm text-dark-200 focus:outline-none focus:border-primary-500"
                defaultValue="manager"
              >
                <option value="manager">Manager View</option>
                <option value="employee">Employee View</option>
                <option value="executive">Executive View</option>
              </select>
            </div>
          </header>

          {/* Page Content */}
          <div className="flex-1 overflow-auto p-6">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.3 }}
            >
              {children}
            </motion.div>
          </div>
        </main>
      </div>
    </div>
  );
}
