'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';

interface Message {
  type: 'user' | 'system' | 'error';
  content: string;
}

interface SatellitePrompt {
  content: string;
  chain: number;
  position: number;
}

interface TaskChatInterfaceProps {
  taskType: string;
  taskId?: number;
}

export default function TaskChatInterface({ taskType, taskId }: TaskChatInterfaceProps) {
  const [inputText, setInputText] = useState('');
  const [messages, setMessages] = useState<Message[]>([
    { type: 'system', content: `Enter your ${taskType} prompt...` }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [satellitePrompts, setSatellitePrompts] = useState<SatellitePrompt[]>([]);
  const [showSatellites, setShowSatellites] = useState(false);
  const endOfMessagesRef = useRef<HTMLDivElement>(null);
  const router = useRouter();

  const getChainTitle = (chainId: number): string => {
    const titles: Record<number, string> = {
      1: 'Chain 1',
      2: 'Chain 2',
      3: 'Chain 3'
    };
    return titles[chainId] || `Chain ${chainId}`;
  };

  const scrollToBottom = () => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || isLoading) return;

    const newMessage: Message = { type: 'user', content: inputText };
    setMessages(prev => [...prev, newMessage]);
    setInputText('');
    setIsLoading(true);
    setShowSatellites(false);

    try {
      // Send to task-specific endpoint
      const taskEndpoint = `/api/tasks/${taskType.toLowerCase().replace(/ /g, '-')}`;
      const response = await fetch(taskEndpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify({
          content: inputText
        })
      });

      if (response.status === 401) {
        router.push('/login');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to process task');
      }

      const data = await response.json();
      setMessages(prev => [
        ...prev,
        { type: 'system', content: `${taskType} task created successfully!` }
      ]);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [
        ...prev,
        { type: 'error', content: 'Failed to save prompt. Please try again.' }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggest = async (e: React.MouseEvent) => {
    e.preventDefault();
    if (!inputText.trim() || isLoading) return;

    setIsLoading(true);
    try {
      const response = await fetch(`/api/tasks/${taskType.toLowerCase().replace(/ /g, '-')}/suggest`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: inputText }),
        credentials: 'include',
      });

      if (response.status === 401) {
        router.push('/login');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to get suggestions');
      }

      const data = await response.json();
      setSatellitePrompts(data.satellites);
      setShowSatellites(true);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [
        ...prev,
        { type: 'error', content: 'Failed to get suggestions. Please try again.' }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const renderSatelliteChains = () => {
    if (!showSatellites || satellitePrompts.length === 0) return null;

    const chains = satellitePrompts.reduce((acc: { [key: number]: SatellitePrompt[] }, prompt: SatellitePrompt) => {
      if (!acc[prompt.chain]) {
        acc[prompt.chain] = [];
      }
      acc[prompt.chain].push(prompt);
      return acc;
    }, {} as { [key: number]: SatellitePrompt[] });

    return (
      <div className="mt-4 space-y-4">
        {Object.entries(chains).map(([chainId, prompts]) => (
          <div key={chainId} className="bg-gray-50 p-4 rounded-lg">
            <h3 className="text-sm font-medium text-gray-700 mb-2">
              {getChainTitle(parseInt(chainId))}
            </h3>
            <div className="flex flex-wrap gap-2">
              {prompts
                .sort((a, b) => a.position - b.position)
                .map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => setInputText(prev => prev ? `${prev} ${prompt.content}` : prompt.content)}
                    className="px-3 py-1 bg-white text-sm text-gray-700 rounded-full border hover:border-blue-500 hover:text-blue-500 transition-colors"
                  >
                    {prompt.content}
                  </button>
                ))}
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="flex flex-col h-[80vh] max-w-3xl mx-auto border border-gray-300 rounded-lg overflow-hidden bg-white">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] p-3 rounded-lg ${
                message.type === 'user'
                  ? 'bg-blue-600 text-white rounded-br-none'
                  : message.type === 'error'
                  ? 'bg-red-50 text-red-600 border border-red-200 rounded-bl-none'
                  : 'bg-gray-200 text-gray-800 rounded-bl-none'
              }`}
            >
              {message.content}
            </div>
          </div>
        ))}
        {renderSatelliteChains()}
      </div>

      {/* Input area */}
      <div className="border-t border-gray-300 p-3 relative">
        <form onSubmit={handleSubmit} className="relative">
          <div className="flex flex-col space-y-2">
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={`Enter your ${taskType} prompt...`}
              className="w-full p-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              disabled={isLoading}
            />
            <div className="flex gap-2">
              <button
                type="button"
                onClick={handleSuggest}
                className="flex-1 px-4 py-2 bg-white text-blue-500 border border-blue-500 rounded-lg hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
                disabled={isLoading}
              >
                {isLoading ? 'Processing...' : 'Suggest'}
              </button>
              <button
                type="submit"
                className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
                disabled={isLoading}
              >
                {isLoading ? 'Processing...' : 'Submit'}
              </button>
            </div>
          </div>
        </form>
      </div>
      <div ref={endOfMessagesRef} />
    </div>
  );
}
