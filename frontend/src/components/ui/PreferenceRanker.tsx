// 'use client';

// import React, { useState } from 'react';
// import { DndProvider, useDrag, useDrop } from 'react-dnd';
// import { HTML5Backend } from 'react-dnd-html5-backend';

// interface ItemProps {
//   id: string;
//   text: string;
//   index: number;
//   moveItem: (fromIndex: number, toIndex: number) => void;
// }

// interface DragItem {
//   index: number;
//   id: string;
//   type: string;
// }

// const PreferenceItem: React.FC<ItemProps> = ({ id, text, index, moveItem }) => {
//   const [, ref] = useDrag({
//     type: 'PREFERENCE',
//     item: { id, index, type: 'PREFERENCE' } as DragItem,
//   });

//   const [, drop] = useDrop({
//     accept: 'PREFERENCE',
//     hover: (draggedItem: DragItem) => {
//       if (draggedItem.index !== index) {
//         moveItem(draggedItem.index, index);
//         draggedItem.index = index;
//       }
//     },
//   });

//   // Combine the refs
//   const itemRef = (el: HTMLDivElement | null) => {
//     ref(drop(el));
//   };

//   return (
//     <div 
//       ref={itemRef} 
//       className="flex items-center bg-gray-50 p-2 rounded mb-2 cursor-move"
//     >
//       <div className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-500 text-white flex items-center justify-center mr-2 text-xs font-medium">
//         {index + 1}
//       </div>
//       <div className="text-sm">{text}</div>
//     </div>
//   );
// };

// interface PreferenceRankerProps {
//   onPreferenceChange: (preferences: string[]) => void;
// }

// const PreferenceRanker: React.FC<PreferenceRankerProps> = ({ onPreferenceChange }) => {
//   const [preferences, setPreferences] = useState<Array<{id: string; text: string}>>([
//     { id: 'background', text: 'Background' },
//     { id: 'character', text: 'Character/Subject' },
//     { id: 'style', text: 'Art Style' },
//     { id: 'color', text: 'Color Palette' },
//     { id: 'lighting', text: 'Lighting' },
//     { id: 'composition', text: 'Composition' },
//   ]);

//   const moveItem = (fromIndex: number, toIndex: number): void => {
//     const updatedPrefs = [...preferences];
//     const [movedItem] = updatedPrefs.splice(fromIndex, 1);
//     updatedPrefs.splice(toIndex, 0, movedItem);
//     setPreferences(updatedPrefs);
//   };

//   const handleApply = (): void => {
//     onPreferenceChange(preferences.map(p => p.id));
//   };

//   return (
//     <DndProvider backend={HTML5Backend}>
//       <div className="space-y-3">
//         <p className="text-sm text-gray-600">Drag to rank your preferences:</p>
//         <div>
//           {preferences.map((pref, index) => (
//             <PreferenceItem
//               key={pref.id}
//               id={pref.id}
//               text={pref.text}
//               index={index}
//               moveItem={moveItem}
//             />
//           ))}
//         </div>
//         <button 
//           onClick={handleApply}
//           className="w-full py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors text-sm font-medium"
//         >
//           Apply Preferences
//         </button>
//       </div>
//     </DndProvider>
//   );
// };

// export default PreferenceRanker;

// src/components/ui/PreferenceRanker.tsx
'use client';

import React, { useState, useEffect } from 'react';
import { DndProvider, useDrag, useDrop } from 'react-dnd';
import { HTML5Backend } from 'react-dnd-html5-backend';

interface ItemProps {
  id: string;
  text: string;
  index: number;
  moveItem: (fromIndex: number, toIndex: number) => void;
}

interface DragItem {
  index: number;
  id: string;
  type: string;
}

const PreferenceItem: React.FC<ItemProps> = ({ id, text, index, moveItem }) => {
  const [, ref] = useDrag({
    type: 'PREFERENCE',
    item: { id, index, type: 'PREFERENCE' } as DragItem,
  });

  const [, drop] = useDrop({
    accept: 'PREFERENCE',
    hover: (draggedItem: DragItem) => {
      if (draggedItem.index !== index) {
        moveItem(draggedItem.index, index);
        draggedItem.index = index;
      }
    },
  });

  // Combine the refs
  const itemRef = (el: HTMLDivElement | null) => {
    ref(drop(el));
  };

  return (
    <div 
      ref={itemRef} 
      className="flex items-center bg-gray-50 p-2 rounded mb-2 cursor-move"
    >
      <div className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-500 text-white flex items-center justify-center mr-2 text-xs font-medium">
        {index + 1}
      </div>
      <div className="text-sm">{text}</div>
    </div>
  );
};

interface PreferenceRankerProps {
  onPreferenceChange: (categories: string[]) => void;
  categories: string[];
}

const PreferenceRanker: React.FC<PreferenceRankerProps> = ({ onPreferenceChange, categories = [] }) => {
  // Initialize with default categories if none provided
  const defaultCategories = [
    'Art & Portraits',
    'Fantasy',
    'Landscapes',
    'Concept Design',
    'Animals',
    'Other'
  ];
  
  const initialCategories = categories.length > 0 ? categories : defaultCategories;
  
  const [preferences, setPreferences] = useState<Array<{id: string; text: string}>>(
    initialCategories.map(cat => ({ id: cat, text: cat }))
  );

  // Update preferences when categories prop changes
  useEffect(() => {
    if (categories && categories.length > 0) {
      setPreferences(categories.map(cat => ({ id: cat, text: cat })));
    }
  }, [categories]);

  const moveItem = (fromIndex: number, toIndex: number): void => {
    const updatedPrefs = [...preferences];
    const [movedItem] = updatedPrefs.splice(fromIndex, 1);
    updatedPrefs.splice(toIndex, 0, movedItem);
    setPreferences(updatedPrefs);
  };

  const handleApply = (): void => {
    onPreferenceChange(preferences.map(p => p.id));
  };

  return (
    <DndProvider backend={HTML5Backend}>
      <div className="space-y-3">
        <p className="text-sm text-gray-600">Drag to rank your category preferences:</p>
        <div>
          {preferences.map((pref, index) => (
            <PreferenceItem
              key={pref.id}
              id={pref.id}
              text={pref.text}
              index={index}
              moveItem={moveItem}
            />
          ))}
        </div>
        <button 
          onClick={handleApply}
          className="w-full py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors text-sm font-medium"
        >
          Apply Ranking
        </button>
      </div>
    </DndProvider>
  );
};

export default PreferenceRanker;