'use client';

import React from 'react';
import Link from 'next/link';

interface Task {
  id: string;
  title: string;
  description: string;
  icon: string;
  route: string;
}

const tasks: Task[] = [
  {
    id: 'text-generation',
    title: 'Text Generation',
    description: 'Generate creative writing, articles, or any text content',
    icon: '✍️',
    route: '/task/text-generation'
  },
  {
    id: 'image-generation',
    title: 'Image Generation',
    description: 'Create unique images from text descriptions',
    icon: '🎨',
    route: '/task/image-generation'
  },
  {
    id: 'code-assistant',
    title: 'Code Assistant',
    description: 'Get help with coding, debugging, and code explanations',
    icon: '💻',
    route: '/task/code-assistant'
  },
  {
    id: 'chat-conversation',
    title: 'Chat Conversation',
    description: 'Have interactive conversations on any topic',
    icon: '💬',
    route: '/task/chat-conversation'
  }
];

interface TaskSelectorProps {
  isAuthenticated: boolean;
}

export default function TaskSelector({ isAuthenticated }: TaskSelectorProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {tasks.map((task) => (
        <div
          key={task.id}
          className="group relative bg-white rounded-lg shadow-md hover:shadow-lg transition-all overflow-hidden border-2 border-gray-200 hover:border-blue-500"
        >
          <Link
            href={isAuthenticated ? task.route : '/login'}
            className="block p-6 hover:bg-blue-50 transition-colors"
          >
            <div className="flex items-start space-x-4">
              <div className="text-4xl">{task.icon}</div>
              <div className="flex-1">
                <div className="flex justify-between items-start">
                  <h3 className="text-lg font-semibold text-gray-800 group-hover:text-blue-600 transition-colors">
                    {task.title}
                  </h3>
                  {!isAuthenticated && (
                    <span className="text-xs text-blue-600 font-medium">
                      Login required
                    </span>
                  )}
                </div>
                <p className="mt-1 text-sm text-gray-700">
                  {task.description}
                </p>
              </div>
            </div>
          </Link>
        </div>
      ))}
    </div>
  );
}
