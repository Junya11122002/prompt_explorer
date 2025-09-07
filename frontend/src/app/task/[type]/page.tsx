'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import dynamic from 'next/dynamic';
import HeaderDashboard from '@/components/ui/HeaderDashboard';

// Dynamically import TaskChatInterface to avoid SSR issues
const TaskChatInterface = dynamic(
  () => import('@/components/prompt/TaskChatInterface'),
  { ssr: false }
);

const TaskPage = () => {
  const params = useParams();
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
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
        if (!data.authenticated) {
          router.push('/login');
          return;
        }

        setIsAuthenticated(true);
      } catch (error) {
        console.error('Auth check failed:', error);
        router.push('/login');
      }
    };

    checkAuth();
  }, [router]);

  if (!isAuthenticated) {
    return null;
  }

  const getTaskTitle = (type: string) => {
    const titles: { [key: string]: string } = {
      'text-generation': 'Text Generation',
      'image-generation': 'Image Generation',
      'code-assistant': 'Code Assistant',
      'chat-conversation': 'Chat Conversation'
    };
    return titles[type] || type.split('-').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <HeaderDashboard />
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">
              {getTaskTitle(params.type as string)}
            </h1>
            <p className="mt-2 text-sm text-gray-600">
              Enter your prompt below and we'll help you generate the perfect {(params.type as string).split('-')[0]} content.
            </p>
          </div>
          <TaskChatInterface taskType={params.type as string} />
        </div>
      </main>
    </div>
  );
};

export default TaskPage;
