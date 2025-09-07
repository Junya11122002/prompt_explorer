'use client';

import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

interface StatisticsProps {
  statistics: any;
}

export default function DatasetStatistics({ statistics }: StatisticsProps) {
  if (!statistics) {
    return <div className="text-center py-4">Loading statistics...</div>;
  }

  const { 
    totalPrimaryPrompts, 
    totalSatellitePrompts, 
    avgSatellitesPerPrimary,
    categoryDistribution,
    promptLengthDistribution 
  } = statistics;

  const categoryData = {
    labels: Object.keys(categoryDistribution || {}),
    datasets: [
      {
        label: 'Prompts by Category',
        data: Object.values(categoryDistribution || {}),
        backgroundColor: [
          'rgba(255, 99, 132, 0.6)',
          'rgba(54, 162, 235, 0.6)',
          'rgba(255, 206, 86, 0.6)',
          'rgba(75, 192, 192, 0.6)',
          'rgba(153, 102, 255, 0.6)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const lengthData = {
    labels: Object.keys(promptLengthDistribution || {}),
    datasets: [
      {
        label: 'Prompt Length Distribution',
        data: Object.values(promptLengthDistribution || {}),
        backgroundColor: 'rgba(75, 192, 192, 0.6)',
        borderWidth: 1,
      },
    ],
  };

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-blue-50 p-4 rounded-lg text-center">
          <p className="text-3xl font-bold text-blue-600">{totalPrimaryPrompts || 0}</p>
          <p className="text-sm text-gray-600">Primary Prompts</p>
        </div>
        
        <div className="bg-green-50 p-4 rounded-lg text-center">
          <p className="text-3xl font-bold text-green-600">{totalSatellitePrompts || 0}</p>
          <p className="text-sm text-gray-600">Satellite Prompts</p>
        </div>
        
        <div className="bg-purple-50 p-4 rounded-lg text-center">
          <p className="text-3xl font-bold text-purple-600">{avgSatellitesPerPrimary?.toFixed(2) || 0}</p>
          <p className="text-sm text-gray-600">Avg. Satellites per Primary</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="h-64">
          <h4 className="text-center font-medium mb-2">Category Distribution</h4>
          <Pie data={categoryData} options={{ maintainAspectRatio: false }} />
        </div>
        
        <div className="h-64">
          <h4 className="text-center font-medium mb-2">Prompt Length Distribution</h4>
          <Bar 
            data={lengthData} 
            options={{ 
              maintainAspectRatio: false,
              scales: {
                y: { beginAtZero: true }
              }
            }} 
          />
        </div>
      </div>
    </div>
  );
}