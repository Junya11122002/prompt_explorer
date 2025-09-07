import React from 'react';

export default function RatePage() {
  const samplePrompts = [
    {
      id: 1,
      content: "Write a story about a magical forest where trees can talk",
      category: "Text Generation",
      currentRating: 4.5,
      totalRatings: 128
    },
    {
      id: 2,
      content: "Create a photorealistic image of a futuristic city at sunset",
      category: "Image Generation",
      currentRating: 4.8,
      totalRatings: 256
    },
    {
      id: 3,
      content: "Implement a binary search tree in Python with detailed comments",
      category: "Code Assistant",
      currentRating: 4.2,
      totalRatings: 89
    },
    {
      id: 4,
      content: "Explain quantum computing to a 10-year-old",
      category: "Chat Conversation",
      currentRating: 4.9,
      totalRatings: 312
    }
  ];

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-center">Rate Prompts</h1>
      <div className="grid gap-6">
        {samplePrompts.map((prompt) => (
          <div key={prompt.id} className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex justify-between items-start mb-4">
              <div>
                <p className="text-lg font-medium mb-2">{prompt.content}</p>
                <span className="inline-block bg-blue-100 text-blue-800 text-sm px-2 py-1 rounded">
                  {prompt.category}
                </span>
              </div>
              <div className="text-right">
                <div className="flex items-center justify-end mb-1">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      className={`w-8 h-8 ${
                        star <= Math.round(prompt.currentRating)
                          ? 'text-yellow-400'
                          : 'text-gray-300'
                      }`}
                    >
                      ★
                    </button>
                  ))}
                </div>
                <p className="text-sm text-gray-600">
                  {prompt.currentRating} ({prompt.totalRatings} ratings)
                </p>
              </div>
            </div>
            <div className="flex gap-2">
              <button className="flex-1 bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 transition">
                Rate this prompt
              </button>
              <button className="flex-1 bg-gray-100 text-gray-700 px-4 py-2 rounded hover:bg-gray-200 transition">
                Try this prompt
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
