import React from 'react';

interface CategoryFilterProps {
  categories: string[];
  selectedCategory: string;
  onCategoryChange: (category: string) => void;
}

export default function CategoryFilter({ 
  categories, 
  selectedCategory, 
  onCategoryChange 
}: CategoryFilterProps) {
  return (
    <div className="space-y-2">
      <div 
        className={`cursor-pointer p-2 rounded ${
          selectedCategory === 'all' ? 'bg-blue-100 text-blue-800' : 'hover:bg-gray-100'
        }`}
        onClick={() => onCategoryChange('all')}
      >
        All Categories
      </div>
      
      {categories.map((category) => (
        <div
          key={category}
          className={`cursor-pointer p-2 rounded ${
            selectedCategory === category ? 'bg-blue-100 text-blue-800' : 'hover:bg-gray-100'
          }`}
          onClick={() => onCategoryChange(category)}
        >
          {category}
        </div>
      ))}
    </div>
  );
}