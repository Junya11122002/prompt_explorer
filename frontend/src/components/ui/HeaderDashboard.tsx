// src/components/ui/Header.tsx
import React from 'react';
import Image from 'next/image';
import Link from 'next/link';
import DBXLogo from '@/components/images/DBX_logo.png';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

const HeaderDashboard: React.FC = () => {
  const router = useRouter();
  const [userName, setUserName] = useState('');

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
  );
};

export default HeaderDashboard;