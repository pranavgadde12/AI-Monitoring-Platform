'use client';

import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState, useEffect } from 'react';

export default function Navigation() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');
    if (token && userData) {
      setUser(JSON.parse(userData));
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    router.push('/login');
  };

  return (
    <nav className="bg-slate-900 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link href="/dashboard" className="flex items-center font-bold text-xl">
              <span className="mr-2">🔍</span>
              AI Ops Copilot
            </Link>
          </div>

          {user && (
            <div className="hidden md:flex space-x-8 items-center">
              <Link href="/dashboard" className="hover:text-blue-400 transition">
                Dashboard
              </Link>
              <Link href="/logs" className="hover:text-blue-400 transition">
                Logs
              </Link>
              <Link href="/chat" className="hover:text-blue-400 transition">
                Chat
              </Link>
              <Link href="/metrics" className="hover:text-blue-400 transition">
                Metrics
              </Link>
            </div>
          )}

          <div className="flex items-center space-x-4">
            {user ? (
              <>
                <span className="text-sm text-gray-400">{user.username}</span>
                <button
                  onClick={handleLogout}
                  className="bg-red-600 hover:bg-red-700 px-4 py-2 rounded transition"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link href="/login" className="hover:text-blue-400 transition">
                  Login
                </Link>
                <Link href="/signup" className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded transition">
                  Sign Up
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
