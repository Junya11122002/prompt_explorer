// src/services/recommendations.ts
export interface Recommendation {
  id: string;
  text: string;
  score: number;
  category: string;
}

// Categorized prompt recommendations
const PROMPT_RECOMMENDATIONS = {
  Clarity: [
    "Be more specific about what you want.",
    "Break down your request into sequential steps.",
    "Define key terms you're using to avoid ambiguity.",
    "Clarify the purpose of your request."
  ],
  Context: [
    "Add more context about why you need this information.",
    "Specify how you'll use the output.",
    "Mention relevant background information.",
    "Indicate your level of familiarity with the subject."
  ],
  Formatting: [
    "Use XML tags to structure your prompt.",
    "Request a specific format for the response (e.g., bullet points, paragraphs).",
    "Ask for step-by-step reasoning in the response.",
    "Specify sections you want included in the response."
  ],
  Examples: [
    "Include an example of your expected output.",
    "Provide both positive and negative examples.",
    "Show a sample format that you prefer.",
    "Include examples of what you don't want."
  ],
  Constraints: [
    "Specify word or character count limits.",
    "Mention any topics to avoid.",
    "Add time period constraints if relevant.",
    "Indicate audience or reading level constraints."
  ]
};

// Keywords to trigger specific recommendations
const KEYWORD_TRIGGERS = {
  "help": ["Context", "Clarity"],
  "write": ["Formatting", "Examples"],
  "explain": ["Clarity", "Examples"],
  "create": ["Formatting", "Constraints"],
  "generate": ["Constraints", "Examples"],
  "analyze": ["Context", "Clarity"],
  "summarize": ["Constraints", "Formatting"],
  "compare": ["Context", "Examples"]
};

// Real-time analysis to find relevant recommendations
export async function generateRecommendations(promptText: string): Promise<Recommendation[]> {
  // In production, you'd have a more sophisticated analysis
  const textLower = promptText.toLowerCase();
  const recommendations: Recommendation[] = [];
  
  // Find triggered categories
  let triggeredCategories = new Set<string>(Object.keys(PROMPT_RECOMMENDATIONS));
  
  // Add keyword-based triggers
  Object.entries(KEYWORD_TRIGGERS).forEach(([keyword, categories]) => {
    if (textLower.includes(keyword)) {
      categories.forEach(cat => triggeredCategories.add(cat));
    }
  });
  
  // Context-specific analysis
  if (promptText.length < 20) {
    triggeredCategories.add('Context');
    triggeredCategories.add('Clarity');
  }
  
  if (!promptText.includes("?") && promptText.length > 30) {
    triggeredCategories.add('Clarity');
  }
  
  if (!/<[^>]+>/.test(promptText) && promptText.length > 50) {
    triggeredCategories.add('Formatting');
  }
  
  if (!textLower.includes("example") && promptText.length > 40) {
    triggeredCategories.add('Examples');
  }
  
  // Generate recommendations from triggered categories
  Array.from(triggeredCategories).forEach(category => {
    if (PROMPT_RECOMMENDATIONS[category as keyof typeof PROMPT_RECOMMENDATIONS]) {
      const categoryRecs = PROMPT_RECOMMENDATIONS[category as keyof typeof PROMPT_RECOMMENDATIONS];
      
      // Only add recommendations that aren't already addressed
      for (const rec of categoryRecs) {
        const recWords = rec.toLowerCase().split(' ');
        // Check if recommendation is already addressed in prompt
        const isAddressed = recWords
          .filter(word => word.length > 4)
          .some(word => textLower.includes(word));
          
        if (!isAddressed) {
          // Calculate relevance score
          const baseScore = 0.5;
          let relevanceScore = baseScore;
          
          // Length-based adjustments
          if (category === 'Context' && promptText.length < 30) relevanceScore += 0.2;
          if (category === 'Formatting' && promptText.length > 50) relevanceScore += 0.15;
          if (category === 'Examples' && !textLower.includes('example')) relevanceScore += 0.25;
          
          // Add slight randomization for variety
          relevanceScore += (Math.random() * 0.1) - 0.05;
          
          recommendations.push({
            id: Math.random().toString(36).substring(2, 9),
            text: rec,
            score: Math.min(0.95, Math.max(0.1, relevanceScore)),
            category
          });
        }
      }
    }
  });
  
  // Sort by score and take top results
  return recommendations
    .sort((a, b) => b.score - a.score)
    .slice(0, 4);
}