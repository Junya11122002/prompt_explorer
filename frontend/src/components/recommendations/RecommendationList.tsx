// src/components/recommendations/RecommendationList.tsx
'use client';

import React from 'react';

export interface Recommendation {
  id: string;
  text: string;
  score: number;
  category: string;
}

interface RecommendationListProps {
  recommendations: Recommendation[];
  onSelect: (recommendation: Recommendation) => void;
}

export default function RecommendationList({ recommendations, onSelect }: RecommendationListProps) {
  if (recommendations.length === 0) {
    return (
      <div className="p-6 text-center border border-gray-200 rounded-lg bg-gray-50">
        <p className="text-gray-500">No recommendations yet. Submit a prompt to see suggestions.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold">Recommendations</h2>
      <div className="grid gap-4 md:grid-cols-2">
        {recommendations.map((rec) => (
          <div 
            key={rec.id}
            onClick={() => onSelect(rec)}
            className="p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
          >
            <div className="flex justify-between items-center mb-2">
              <span className="px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded-full">
                {rec.category}
              </span>
              <span className="text-sm text-gray-600">
                Score: {rec.score.toFixed(2)}
              </span>
            </div>
            <p className="text-gray-800">{rec.text}</p>
          </div>
        ))}
      </div>
    </div>
  );
}