// // src/services/promptRecommendations.ts
// export interface PromptRecommendation {
//   id: string;
//   text: string;
//   category: string;
//   score: number;
// }

// // Function to get mock prompt recommendations
// export async function getRelevantPrompts(inputText: string): Promise<PromptRecommendation[]> {
//   if (!inputText || inputText.trim().length < 5) {
//     return [];
//   }
  
//   // Simple frontend-only implementation
//   return generateMockRecommendations(inputText);
// }

// // Generate mock recommendations based on input text
// function generateMockRecommendations(inputText: string): PromptRecommendation[] {
//   const textLower = inputText.toLowerCase();
//   const recommendations: PromptRecommendation[] = [];
  
//   // Writing-related recommendations
//   if (textLower.includes('write') || textLower.includes('blog') || textLower.includes('article')) {
//     recommendations.push({
//       id: 'write_1',
//       text: 'Write a blog post about technology trends in 2025',
//       category: 'Writing',
//       score: 0.95
//     });
//     recommendations.push({
//       id: 'write_2',
//       text: 'Write a persuasive essay arguing for renewable energy adoption',
//       category: 'Writing',
//       score: 0.92
//     });
//     recommendations.push({
//       id: 'write_3',
//       text: 'Write a product review comparing the latest smartphones',
//       category: 'Writing',
//       score: 0.88
//     });
//   }
  
//   // Analysis-related recommendations
//   if (textLower.includes('analyze') || textLower.includes('examine') || textLower.includes('compare')) {
//     recommendations.push({
//       id: 'analyze_1',
//       text: 'Analyze the impact of climate change on agricultural production',
//       category: 'Analysis',
//       score: 0.94
//     });
//     recommendations.push({
//       id: 'analyze_2',
//       text: 'Compare and contrast traditional education with online learning',
//       category: 'Analysis',
//       score: 0.91
//     });
//   }
  
//   // Explanation-related recommendations
//   if (textLower.includes('explain') || textLower.includes('describe') || textLower.includes('how')) {
//     recommendations.push({
//       id: 'explain_1',
//       text: 'Explain the concept of machine learning to a beginner',
//       category: 'Explanation',
//       score: 0.93
//     });
//     recommendations.push({
//       id: 'explain_2',
//       text: 'Describe how blockchain technology works and its potential applications',
//       category: 'Explanation',
//       score: 0.90
//     });
//   }
  
//   // Add some default recommendations if none matched
//   if (recommendations.length === 0) {
//     recommendations.push({
//       id: 'default_1',
//       text: 'Explain the significance of artificial intelligence in modern healthcare',
//       category: 'Explanation',
//       score: 0.85
//     });
//     recommendations.push({
//       id: 'default_2',
//       text: 'Write a story about a character who discovers a hidden talent',
//       category: 'Creative',
//       score: 0.82
//     });
//     recommendations.push({
//       id: 'default_3',
//       text: 'Discuss the ethical implications of autonomous vehicles',
//       category: 'Discussion',
//       score: 0.80
//     });
//     recommendations.push({
//       id: 'default_4',
//       text: 'Create a step-by-step guide for beginning meditation',
//       category: 'Guide',
//       score: 0.78
//     });
//   }
  
//   // Add a recommendation that always includes part of the user's input for relevance
//   const words = textLower.split(' ').filter(w => w.length > 3);
//   if (words.length > 0) {
//     const userTopic = words[Math.floor(Math.random() * words.length)];
//     recommendations.push({
//       id: `custom_${userTopic}`,
//       text: `Write about the future of ${userTopic} and its impact on society`,
//       category: 'Custom',
//       score: 0.98
//     });
//   }
  
//   // Sort by score and return
//   return recommendations.sort((a, b) => b.score - a.score).slice(0, 5);
// }

export interface PromptRecommendation {
  id: string;
  text: string;
  category: string;
  score: number;
}

// export interface PromptRecommendation {
//   id: string;
//   text: string;
//   category: string;
//   score: number;
// }

export async function getRelevantPrompts(
  inputText: string,
  category: string = 'all',
  preferences: string[] = []
): Promise<PromptRecommendation[]> {
  if (!inputText || inputText.trim().length < 5) {
    return [];
  }
  
  try {
    const response = await fetch('/api/recommend', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        input: inputText,
        category,
        preferences
      }),
    });
    
    if (!response.ok) {
      console.error('API error:', response.statusText);
      return fallbackRecommendations(inputText);
    }
    
    const data = await response.json();
    return data.recommendations;
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    return fallbackRecommendations(inputText);
  }
}

function fallbackRecommendations(inputText: string): PromptRecommendation[] {
  const textLower = inputText.toLowerCase();
  const recommendations: PromptRecommendation[] = [];
  
  // Art-related recommendations
  if (textLower.includes('portrait') || textLower.includes('painting')) {
    recommendations.push({
      id: 'art_1',
      text: 'Create a portrait painting with vibrant colors and abstract elements',
      category: 'Art',
      score: 0.95
    });
    recommendations.push({
      id: 'art_2',
      text: 'Generate a digital painting with surrealist themes',
      category: 'Art',
      score: 0.92
    });
  }
  
  // Fantasy-related recommendations
  if (textLower.includes('fantasy') || textLower.includes('magical') || textLower.includes('dragon')) {
    recommendations.push({
      id: 'fantasy_1',
      text: 'Create a fantasy scene with dragons and castle in the mountains',
      category: 'Fantasy',
      score: 0.94
    });
    recommendations.push({
      id: 'fantasy_2',
      text: 'Generate an image of a magical forest with glowing elements',
      category: 'Fantasy',
      score: 0.90
    });
  }
  
  // Add default recommendations if none matched
  if (recommendations.length === 0) {
    recommendations.push({
      id: 'default_1',
      text: 'Create a futuristic cityscape with neon lights',
      category: 'Cityscape',
      score: 0.85
    });
    recommendations.push({
      id: 'default_2',
      text: 'Generate an image of a sunset over the ocean',
      category: 'Landscape',
      score: 0.82
    });
  }
  
  return recommendations;
}