'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import Image from 'next/image';
import DBXLogo from '@/components/images/DBX_logo.png';
import TaskSelector from '@/components/ui/TaskSelector';
import PromptChatInterface from '@/components/prompt/PromptChatInterface';

export default function Dashboard() {
  const router = useRouter();
  const [userName, setUserName] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [preferences, setPreferences] = useState<string[]>([]);

  useEffect(() => {
    // Check if user is logged in
    const checkAuth = async () => {
      try {
        const response = await fetch('/api/auth/check', {
          credentials: 'include'
        });
        
        if (!response.ok) {
          router.push('/login');
          return;
        }

        const data = await response.json();
        setUserName(data.name);
      } catch (error) {
        console.error('Auth check failed:', error);
        router.push('/login');
      }
    };

    checkAuth();
  }, [router]);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-4 px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-8">
              <Link href="/dashboard" className="flex-shrink-0 hover:opacity-80 transition-opacity">
                <Image
                  src={DBXLogo.src}
                  alt="DBX Logo"
                  width={100}
                  height={40}
                  priority
                />
              </Link>
              <h1 className="text-2xl font-bold text-gray-900">
                Welcome, {userName || 'User'}
              </h1> 
              <Link 
            href="/rate"
            className="px-4 py-2 text-gray-600 hover:text-gray-800 font-medium hover:bg-gray-50 transition-colors rounded-md flex items-center"
          >
            <span className="mr-1">★</span>
            Rate Prompts
          </Link>
            </div>
            <button
              onClick={() => router.push('/logout')}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-red-600 hover:bg-red-700 transition-colors"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="space-y-8">
          {/* Tasks Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Available Tasks</h2>
            <p className="text-gray-600 mb-6">
              Select a task to get started with AI-powered assistance.
            </p>
            <TaskSelector isAuthenticated={true} />
          </div>

          {/* Recent Prompts Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Prompt</h2>
            <p className="text-gray-600 mb-6">
              Need to quickly test a prompt? Use the interface below to try it out.
            </p>
            <PromptChatInterface taskType="quick" />
          </div>
        </div>
      </main>
    </div>
  );
}
