// src/components/ui/Header.tsx
import React from 'react';
import Image from 'next/image';
import Link from 'next/link';
import DBXLogo from '@/components/images/DBX_logo.png';

const Header: React.FC = () => {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="container mx-auto px-4 py-4 flex justify-between items-center">
        <div className="flex items-center">
          <Link href="/" className="mr-3 hover:opacity-80 transition-opacity">
            <Image 
              src={DBXLogo.src} 
              alt="DBX Logo"  
              width={100} 
              height={40} 
            />
          </Link>

          <div className="text-center">
            <h1 className="text-xl font-bold text-gray-800">Prompt Explorer</h1>
            <p className="text-sm text-gray-500">10,000 prompts available</p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <Link 
            href="/rate"
            className="px-4 py-2 text-gray-600 hover:text-gray-800 font-medium hover:bg-gray-50 transition-colors rounded-md flex items-center"
          >
            <span className="mr-1">★</span>
            Rate Prompts
          </Link>
          <Link 
            href="/login"
            className="px-4 py-2 text-indigo-600 hover:text-indigo-800 font-medium border border-indigo-600 rounded-md hover:bg-indigo-50 transition-colors"
          >
            Sign In
          </Link>
          <Link 
            href="/register"
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 transition-colors font-medium"
          >
            Sign Up
          </Link>
        </div>
      </div>
    </header>
  );
};

export default Header;