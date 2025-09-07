
'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import dynamic from 'next/dynamic';
import Header from '@/components/ui/Header';
import DatasetStatistics from '@/components/ui/DatasetStatistics';
import TaskSelector from '@/components/ui/TaskSelector';

// Dynamically import ChatInterface with no SSR to avoid hydration issues
const ChatInterface = dynamic(
  () => import('@/components/prompt/ChatInterface'),
  { ssr: false }
);

// Auth navigation component
const AuthNav = () => (
  <div className="flex justify-end space-x-4 p-4 bg-white shadow-sm">
    <Link 
      href="/login"
      className="text-blue-600 hover:text-blue-800 font-medium"
    >
      Login
    </Link>
    <Link 
      href="/register"
      className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors font-medium"
    >
      Register
    </Link>
  </div>
);

export default function Home() {
  const [mounted, setMounted] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Check authentication status
  const checkAuth = async () => {
    try {
      const response = await fetch('/api/auth/check', {
        credentials: 'include'
      });
      setIsAuthenticated(response.ok);
    } catch (error) {
      console.error('Auth check failed:', error);
      setIsAuthenticated(false);
    }
  };

  // Only render client-side
  useEffect(() => {
    checkAuth();
    setMounted(true);
  }, []);

  // Fallback data when API is not available
  const fallbackCategories = [
    'General',
    'Creative Writing',
    'Technical',
    'Academic',
    'Business',
    'Social Media'
  ];

  const fallbackStatistics = {
    totalPrompts: 1000,
    activeUsers: 500,
    averageRating: 4.5
  };

  if (!mounted) {
    return null;
  }

  return (
    <>
      {/* <AuthNav /> */}
      <div className="min-h-screen bg-gray-50">
        <Header />
        
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="max-w-4xl mx-auto">
            <div className="bg-white shadow rounded-lg p-8 mb-8">
              <h1 className="text-3xl font-bold text-gray-900 mb-4">
                Welcome to Prompt Explorer
              </h1>
              <p className="text-lg text-gray-600">
                Choose a task to get started with AI-powered assistance.
              </p>
            </div>

            <TaskSelector isAuthenticated={isAuthenticated} />

            {isAuthenticated && (
              <div className="mt-8 p-6 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg text-white shadow-lg">
                <h3 className="text-xl font-semibold mb-2">Unlock Full Potential</h3>
                <p className="mb-4 text-indigo-100">
                  Create an account to save your prompts, track your history, and get personalized recommendations.
                </p>
                <Link 
                  href="/register"
                  className="inline-block bg-white text-indigo-600 px-6 py-2 rounded-md hover:bg-indigo-50 transition-colors font-medium"
                >
                  Get Started →
                </Link>
              </div>
            )}
          </div>
        </main>
      </div>
    </>
  );
}
