'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';

declare global {
  namespace JSX {
    interface IntrinsicElements {
      div: React.DetailedHTMLProps<React.HTMLAttributes<HTMLDivElement>, HTMLDivElement>;
      form: React.DetailedHTMLProps<React.FormHTMLAttributes<HTMLFormElement>, HTMLFormElement>;
      input: React.DetailedHTMLProps<React.InputHTMLAttributes<HTMLInputElement>, HTMLInputElement>;
      button: React.DetailedHTMLProps<React.ButtonHTMLAttributes<HTMLButtonElement>, HTMLButtonElement>;
      h3: React.DetailedHTMLProps<React.HTMLAttributes<HTMLHeadingElement>, HTMLHeadingElement>;
      svg: React.SVGProps<SVGSVGElement>;
      path: React.SVGProps<SVGPathElement>;
    }
  }
}

interface Message {
  role: string;
  content: string;
}

interface SatellitePrompt {
  content: string;
  chain: number;
  position: number;
}

interface PromptChatInterfaceProps {
  taskType: string;
}

const PromptChatInterface: React.FC<PromptChatInterfaceProps> = ({ taskType }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [satellitePrompts, setSatellitePrompts] = useState<SatellitePrompt[]>([]);
  const [showSatellites, setShowSatellites] = useState(false);
  const router = useRouter();

  const getChainTitle = (chainId: number): string => {
    const titles: Record<number, string> = {
      1: 'Chain 1',
      2: 'Chain 2',
      3: 'Chain 3'
    };
    return titles[chainId] || `Chain ${chainId}`;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    setIsLoading(true);
    setShowSatellites(false);

    try {
      const response = await fetch(`/api/prompts`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: inputValue,
          type: taskType || 'general',
          category: 'Other'
        }),
        credentials: 'include',
      });

      if (response.status === 401) {
        router.push('/login');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to send message');
      }

      const data = await response.json();

      setMessages(prev => [
        ...prev,
        { role: 'user', content: inputValue },
        { role: 'assistant', content: data.message },
      ]);

      setInputValue('');
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to send message. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggest = async (e: React.MouseEvent) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    setIsLoading(true);
    try {
      const response = await fetch('/api/prompts/suggest', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: inputValue }),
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
      alert('Failed to get suggestions. Please try again.');
    } finally {
      setIsLoading(false);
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
                    onClick={() => setInputValue(prev => prev ? `${prev} ${prompt.content}` : prompt.content)}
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
    <div className="flex flex-col h-[600px] bg-white rounded-lg shadow-md">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[70%] rounded-lg p-3 ${message.role === 'user' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-800'}`}
            >
              {message.content}
            </div>
          </div>
        ))}
        {renderSatelliteChains()}
      </div>
      <form onSubmit={handleSubmit} className="p-4 border-t">
        <div className="flex flex-col space-y-3">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Type your prompt here..."
            className="w-full p-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={isLoading}
          />
          <div className="flex gap-2">
            <button
              type="button"
              onClick={handleSuggest}
              className="flex-1 px-4 py-2 bg-white text-blue-500 border border-blue-500 rounded-md hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
              disabled={isLoading}
            >
              {isLoading ? 'Processing...' : 'Suggest'}
            </button>
            <button
              type="submit"
              className="flex-1 px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
              disabled={isLoading}
            >
              {isLoading ? (
                'Processing...'
              ) : (
                <>
                  Submit
                  <svg
                    className="w-5 h-5 ml-2 inline"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
                    />
                  </svg>
                </>
              )}
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default PromptChatInterface;
