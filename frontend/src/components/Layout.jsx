import React, { useState } from 'react'
import { Outlet, NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard,
  Package,
  Bot,
  BarChart3,
  GitBranch,
  FileText,
  Menu,
  X,
  Bell,
  Dna,
  ChevronRight,
} from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard', exact: true },
  { to: '/products', icon: Package, label: 'Products' },
  { to: '/agents', icon: Bot, label: 'AI Agents' },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
  { to: '/workflows', icon: GitBranch, label: 'Workflows' },
  { to: '/documents', icon: FileText, label: 'Documents' },
]

function SidebarContent({ onClose }) {
  const location = useLocation()

  return (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className="flex items-center justify-between px-6 py-5 border-b border-indigo-700">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center">
            <Dna className="w-5 h-5 text-indigo-600" />
          </div>
          <div>
            <span className="text-white font-bold text-lg leading-none">BioMed PM</span>
            <p className="text-indigo-300 text-xs mt-0.5">AI Platform</p>
          </div>
        </div>
        {onClose && (
          <button onClick={onClose} className="text-indigo-300 hover:text-white lg:hidden">
            <X className="w-5 h-5" />
          </button>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map(({ to, icon: Icon, label, exact }) => {
          const isActive = exact
            ? location.pathname === to
            : location.pathname.startsWith(to)
          return (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all group ${
                isActive
                  ? 'bg-white/20 text-white'
                  : 'text-indigo-200 hover:bg-white/10 hover:text-white'
              }`}
            >
              <Icon className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-white' : 'text-indigo-300 group-hover:text-white'}`} />
              <span className="flex-1">{label}</span>
              {isActive && <ChevronRight className="w-4 h-4 text-indigo-300" />}
            </NavLink>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="px-4 py-4 border-t border-indigo-700">
        <div className="flex items-center gap-3 px-3 py-2 rounded-lg bg-white/10">
          <div className="w-8 h-8 rounded-full bg-indigo-400 flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
            HC
          </div>
          <div className="min-w-0">
            <p className="text-white text-sm font-medium truncate">Healthcare Admin</p>
            <p className="text-indigo-300 text-xs truncate">admin@biomed.io</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()

  const getPageTitle = () => {
    const path = location.pathname
    if (path === '/') return 'Dashboard'
    if (path.startsWith('/products/new')) return 'New Product'
    if (path.startsWith('/products/') && path !== '/products') return 'Product Detail'
    if (path.startsWith('/products')) return 'Products'
    if (path.startsWith('/agents/')) return 'AI Agent'
    if (path.startsWith('/agents')) return 'AI Agents'
    if (path.startsWith('/analytics')) return 'Analytics'
    if (path.startsWith('/workflows')) return 'Workflows'
    if (path.startsWith('/documents')) return 'Documents'
    return 'BioMed PM'
  }

  return (
    <div className="flex h-screen overflow-hidden bg-gray-50">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-20 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar - mobile */}
      <div
        className={`fixed inset-y-0 left-0 w-64 bg-indigo-700 z-30 transform transition-transform duration-300 lg:hidden ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <SidebarContent onClose={() => setSidebarOpen(false)} />
      </div>

      {/* Sidebar - desktop */}
      <div className="hidden lg:flex lg:flex-shrink-0">
        <div className="w-64 bg-indigo-700 flex flex-col">
          <SidebarContent />
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 flex-shrink-0">
          <div className="flex items-center justify-between px-4 py-4 sm:px-6">
            <div className="flex items-center gap-4">
              <button
                onClick={() => setSidebarOpen(true)}
                className="lg:hidden p-2 rounded-lg text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors"
              >
                <Menu className="w-5 h-5" />
              </button>
              <h1 className="text-xl font-bold text-gray-900">{getPageTitle()}</h1>
            </div>
            <div className="flex items-center gap-3">
              <button className="relative p-2 rounded-lg text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors">
                <Bell className="w-5 h-5" />
                <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full"></span>
              </button>
              <div className="w-8 h-8 rounded-full bg-indigo-600 flex items-center justify-center text-white text-sm font-bold cursor-pointer">
                HC
              </div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
