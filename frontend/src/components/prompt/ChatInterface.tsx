// // src/components/prompt/ChatInterface.tsx
// 'use client';

// import React, { useState, useEffect, useRef } from 'react';
// import { getRelevantPrompts } from '@/services/promptRecommendations';
// import { PromptRecommendation } from '@/services/promptRecommendations';

// export default function ChatInterface() {
//   const [inputText, setInputText] = useState('');
//   const [recommendations, setRecommendations] = useState<PromptRecommendation[]>([]);
//   const [showRecommendations, setShowRecommendations] = useState(false);
//   const [isLoading, setIsLoading] = useState(false);
//   const [messages, setMessages] = useState<{type: 'user' | 'system', content: string}[]>([
//     {type: 'system', content: 'Type your prompt'}
//   ]);
  
//   const inputRef = useRef<HTMLTextAreaElement>(null);
//   const endOfMessagesRef = useRef<HTMLDivElement>(null);

//   // Debounce function for real-time prompt recommendations
//   useEffect(() => {
//     const timer = setTimeout(async () => {
//       if (inputText.trim().length > 5) {
//         setIsLoading(true);
//         const recs = await getRelevantPrompts(inputText);
//         setRecommendations(recs);
//         setShowRecommendations(recs.length > 0);
//         setIsLoading(false);
//       } else {
//         setShowRecommendations(false);
//       }
//     }, 500);

//     return () => clearTimeout(timer);
//   }, [inputText]);

//   // Auto-scroll to bottom of messages
//   useEffect(() => {
//     endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
//   }, [messages]);

//   // Auto-resize textarea
//   useEffect(() => {
//     if (inputRef.current) {
//       inputRef.current.style.height = 'auto';
//       inputRef.current.style.height = `${inputRef.current.scrollHeight}px`;
//     }
//   }, [inputText]);

//   const handleSubmit = (e: React.FormEvent) => {
//     e.preventDefault();
//     if (!inputText.trim()) return;
    
//     // Add user message
//     setMessages(prev => [...prev, {type: 'user', content: inputText}]);
    
//     // Simulate system response (in a real app, you'd call an LLM API)
//     setTimeout(() => {
//       setMessages(prev => [...prev, {
//         type: 'system', 
//         content: 'AI response comes here...'
//       }]);
//     }, 500);
    
//     setInputText('');
//     setShowRecommendations(false);
//   };

//   const useRecommendation = (rec: PromptRecommendation) => {
//     // Replace the current input with the recommended prompt
//     setInputText(rec.text);
//     setShowRecommendations(false);
//     inputRef.current?.focus();
//   };

//   return (
//     <div className="flex flex-col h-[80vh] max-w-3xl mx-auto border border-gray-300 rounded-lg overflow-hidden bg-white">
//       {/* Messages area */}
//       <div className="flex-1 overflow-y-auto p-4 space-y-4">
//         {messages.map((msg, index) => (
//           <div 
//             key={index}
//             className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
//           >
//             <div 
//               className={`max-w-[80%] p-3 rounded-lg ${
//                 msg.type === 'user' 
//                   ? 'bg-blue-600 text-white rounded-br-none' 
//                   : 'bg-gray-200 text-gray-800 rounded-bl-none'
//               }`}
//             >
//               {msg.content}
//             </div>
//           </div>
//         ))}
//         <div ref={endOfMessagesRef} />
//       </div>
      
//       {/* Input area */}
//       <div className="border-t border-gray-300 p-3 relative">
//         <form onSubmit={handleSubmit} className="relative">
//           <textarea
//             ref={inputRef}
//             value={inputText}
//             onChange={(e) => setInputText(e.target.value)}
//             className="w-full resize-none overflow-hidden py-3 px-4 pr-12 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//             placeholder="Start typing your prompt..."
//             rows={1}
//             onKeyDown={(e) => {
//               if (e.key === 'Enter' && !e.shiftKey) {
//                 e.preventDefault();
//                 handleSubmit(e);
//               }
//             }}
//           />
//           <button
//             type="submit"
//             className="absolute right-2 bottom-2 p-2 rounded-full bg-blue-600 text-white hover:bg-blue-700"
//           >
//             <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
//               <line x1="22" y1="2" x2="11" y2="13"></line>
//               <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
//             </svg>
//           </button>
//         </form>
        
//         {/* Complete prompt recommendations popup */}
//         {showRecommendations && (
//           <div className="absolute bottom-full left-0 w-full mb-2 bg-white border border-gray-300 rounded-lg shadow-lg max-h-80 overflow-y-auto z-10">
//             <div className="sticky top-0 bg-gray-50 p-2 border-b border-gray-300">
//               <h3 className="text-sm font-medium text-gray-700">Recommended prompts:</h3>
//             </div>
//             <div className="divide-y divide-gray-100">
//               {recommendations.map((rec) => (
//                 <div 
//                   key={rec.id}
//                   onClick={() => useRecommendation(rec)}
//                   className="p-3 hover:bg-blue-50 cursor-pointer transition-colors"
//                 >
//                   <div className="flex items-center justify-between mb-1">
//                     <span className="text-xs px-2 py-1 bg-blue-100 text-blue-800 rounded-full">
//                       {rec.category}
//                     </span>
//                   </div>
//                   <p className="text-sm text-gray-800">{rec.text}</p>
//                 </div>
//               ))}
//             </div>
//           </div>
//         )}
        
//         {/* Loading indicator */}
//         {isLoading && (
//           <div className="absolute bottom-full left-0 w-full mb-2 p-2 bg-white border border-gray-300 rounded-lg shadow-lg text-center">
//             <div className="flex items-center justify-center space-x-2">
//               <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '0ms' }}></div>
//               <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '150ms' }}></div>
//               <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '300ms' }}></div>
//             </div>
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }



'use client';

import React, { useState, useEffect, useRef } from 'react';
import { getRelevantPrompts } from '@/services/promptRecommendations';
import { PromptRecommendation } from '@/services/promptRecommendations';

interface ChatInterfaceProps {
  category?: string;
  preferences?: string[];
}

export default function ChatInterface({ category = 'all', preferences = [] }: ChatInterfaceProps) {
  const [inputText, setInputText] = useState('');
  const [recommendations, setRecommendations] = useState<PromptRecommendation[]>([]);
  const [showRecommendations, setShowRecommendations] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [messages, setMessages] = useState<{type: 'user' | 'system', content: string}[]>([
    {type: 'system', content: 'Start typing to see relevant prompt suggestions.'}
  ]);
  
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const endOfMessagesRef = useRef<HTMLDivElement>(null);

  // Store the last fetched input to avoid duplicate requests
  const lastFetchedInput = useRef(inputText);

  // Fetch recommendations when input changes or when category/preferences change
  useEffect(() => {
    const fetchRecommendations = async () => {
      // Only fetch if the input is different from last fetched and long enough
      if (inputText.trim().length > 5 && inputText !== lastFetchedInput.current) {
        setIsLoading(true);
        try {
          const recs = await getRelevantPrompts(inputText, category, preferences);
          setRecommendations(recs);
          setShowRecommendations(recs.length > 0);
          // Update last fetched input
          lastFetchedInput.current = inputText;
        } catch (error) {
          console.error('Error fetching recommendations:', error);
        } finally {
          setIsLoading(false);
        }
      } else if (inputText.trim().length <= 5) {
        setShowRecommendations(false);
      }
    };
    
    // Only start the timer if the input has changed from last fetched
    if (inputText !== lastFetchedInput.current) {
      const timer = setTimeout(fetchRecommendations, 1000); // Increased debounce time
      return () => clearTimeout(timer);
    }
  }, [inputText, category, preferences]);

  // Auto-scroll to bottom of messages
  useEffect(() => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = `${inputRef.current.scrollHeight}px`;
    }
  }, [inputText]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    
    // Add user message
    setMessages(prev => [...prev, {type: 'user', content: inputText}]);
    
    // Add system response
    setTimeout(() => {
      setMessages(prev => [...prev, {
        type: 'system', 
        content: 'I received your prompt. You can try another one!'
      }]);
    }, 500);
    
    setInputText('');
    setShowRecommendations(false);
  };

  const useRecommendation = (rec: PromptRecommendation) => {
    setInputText(rec.text);
    setShowRecommendations(false);
    inputRef.current?.focus();
  };

  return (
    <div className="flex flex-col h-[600px] bg-white border border-gray-200 rounded-lg shadow overflow-hidden">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, index) => (
          <div 
            key={index}
            className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div 
              className={`max-w-[80%] p-3 rounded-lg ${
                msg.type === 'user' 
                  ? 'bg-blue-600 text-white rounded-br-none' 
                  : 'bg-gray-100 text-gray-800 rounded-bl-none'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
        <div ref={endOfMessagesRef} />
      </div>
      
      {/* Input area */}
      <div className="border-t border-gray-200 p-3 relative">
        <form onSubmit={handleSubmit} className="relative">
          <textarea
            ref={inputRef}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            className="w-full resize-none overflow-hidden py-3 px-4 pr-12 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Type to see prompt suggestions..."
            rows={1}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
          />
          <button
            type="submit"
            className="absolute right-2 bottom-2 p-2 rounded-full bg-blue-600 text-white hover:bg-blue-700"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </form>
        
        {/* Recommendations popup */}
        {showRecommendations && (
          <div className="absolute bottom-full left-0 w-full mb-2 bg-white border border-gray-300 rounded-lg shadow-lg max-h-80 overflow-y-auto z-10">
            <div className="sticky top-0 bg-gray-50 p-2 border-b border-gray-200">
              <h3 className="text-sm font-medium text-gray-700">Recommended prompts:</h3>
            </div>
            <div className="divide-y divide-gray-100">
              {recommendations.map((rec) => (
                <div 
                  key={rec.id}
                  onClick={() => useRecommendation(rec)}
                  className="p-3 hover:bg-blue-50 cursor-pointer transition-colors"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs px-2 py-1 bg-blue-100 text-blue-800 rounded-full">
                      {rec.category}
                    </span>
                    <span className="text-xs text-gray-500">
                      Score: {rec.score.toFixed(2)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-800">{rec.text}</p>
                </div>
              ))}
            </div>
          </div>
        )}
        
        {/* Loading indicator */}
        {isLoading && (
          <div className="absolute bottom-full left-0 w-full mb-2 p-2 bg-white border border-gray-300 rounded-lg shadow-lg text-center">
            <div className="flex items-center justify-center space-x-2">
              <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '0ms' }}></div>
              <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '150ms' }}></div>
              <div className="w-2 h-2 rounded-full bg-blue-600 animate-bounce" style={{ animationDelay: '300ms' }}></div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}