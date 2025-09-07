-- Mock data for prompt_exploration database (existing schema only)
-- Reset data but maintain structure
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE User;
TRUNCATE TABLE Tag;
TRUNCATE TABLE Item;
TRUNCATE TABLE Item_Tag;
TRUNCATE TABLE Task;
TRUNCATE TABLE Prompt;
TRUNCATE TABLE Task_Prompt;
TRUNCATE TABLE Output;
TRUNCATE TABLE Rating;
SET FOREIGN_KEY_CHECKS = 1;

-- Populate User table
INSERT INTO User (UserID, Name, Email, Password) VALUES
(1, 'Junya Ogawa', 'junya@example.com', '$2a$10$hACwQ5oXsMUB5bkfbDQzD.zcG7OVB91BmKAy/4lGsH3CDRIIw7d6m'), -- password: password123
(2, 'Alice Smith', 'alice@example.com', '$2a$10$hACwQ5oXsMUB5bkfbDQzD.zcG7OVB91BmKAy/4lGsH3CDRIIw7d6m'),
(3, 'Bob Johnson', 'bob@example.com', '$2a$10$hACwQ5oXsMUB5bkfbDQzD.zcG7OVB91BmKAy/4lGsH3CDRIIw7d6m'),
(4, 'Carol Williams', 'carol@example.com', '$2a$10$hACwQ5oXsMUB5bkfbDQzD.zcG7OVB91BmKAy/4lGsH3CDRIIw7d6m'),
(5, 'Dave Brown', 'dave@example.com', '$2a$10$hACwQ5oXsMUB5bkfbDQzD.zcG7OVB91BmKAy/4lGsH3CDRIIw7d6m');

-- Populate Tag table
INSERT INTO Tag (TagID, Tag) VALUES
(1, 'creative'),
(2, 'technical'),
(3, 'formal'),
(4, 'casual'),
(5, 'business'),
(6, 'academic'),
(7, 'marketing'),
(8, 'personal'),
(9, 'AI'),
(10, 'code'),
(11, 'writing'),
(12, 'travel'),
(13, 'food'),
(14, 'science'),
(15, 'history');

-- Populate Item table
INSERT INTO Item (ItemID, Name, Description) VALUES
(1, 'Vacation Planner', 'Tool for planning vacations with AI'),
(2, 'Blog Post Generator', 'Creates blog post outlines and drafts'),
(3, 'Code Documentation', 'Generates documentation for code'),
(4, 'Email Composer', 'Helps draft professional emails'),
(5, 'Recipe Creator', 'Generates recipes based on ingredients'),
(6, 'Study Guide', 'Creates study materials for different subjects'),
(7, 'Marketing Copy', 'Generates marketing materials'),
(8, 'Personal Bio', 'Creates professional and personal bios'),
(9, 'Tech Explainer', 'Simplifies technical concepts'),
(10, 'Historical Fiction', 'Generates historical fiction scenarios');

-- Populate Item_Tag table
INSERT INTO Item_Tag (ItemID, TagID) VALUES
(1, 12), -- Vacation Planner - travel
(1, 4),  -- Vacation Planner - casual
(2, 11), -- Blog Post Generator - writing
(2, 7),  -- Blog Post Generator - marketing
(3, 10), -- Code Documentation - code
(3, 2),  -- Code Documentation - technical
(4, 5),  -- Email Composer - business
(4, 3),  -- Email Composer - formal
(5, 13), -- Recipe Creator - food
(5, 4),  -- Recipe Creator - casual
(6, 6),  -- Study Guide - academic
(6, 14), -- Study Guide - science
(7, 7),  -- Marketing Copy - marketing
(7, 5),  -- Marketing Copy - business
(8, 8),  -- Personal Bio - personal
(8, 11), -- Personal Bio - writing
(9, 2),  -- Tech Explainer - technical
(9, 9),  -- Tech Explainer - AI
(10, 15), -- Historical Fiction - history
(10, 11); -- Historical Fiction - writing

-- Populate Prompt table with primary prompts
INSERT INTO Prompt (PromptID, Content, Type, Category, Time) VALUES
(1, 'Design a travel itinerary', 'task', 'travel', NOW() - INTERVAL 10 DAY),
(2, 'Write a blog post about', 'task', 'writing', NOW() - INTERVAL 9 DAY),
(3, 'Create documentation for', 'task', 'technical', NOW() - INTERVAL 8 DAY),
(4, 'Draft an email regarding', 'task', 'business', NOW() - INTERVAL 7 DAY),
(5, 'Generate a recipe for', 'task', 'food', NOW() - INTERVAL 6 DAY),
(6, 'Create a study guide on', 'task', 'academic', NOW() - INTERVAL 5 DAY),
(7, 'Write marketing copy for', 'task', 'marketing', NOW() - INTERVAL 4 DAY),
(8, 'Create a personal bio for', 'task', 'personal', NOW() - INTERVAL 3 DAY),
(9, 'Explain the concept of', 'task', 'technical', NOW() - INTERVAL 2 DAY),
(10, 'Write a historical fiction scene about', 'task', 'creative', NOW() - INTERVAL 1 DAY);

-- Populate Prompt table with complementary prompts for persona
INSERT INTO Prompt (PromptID, Content, Type, Category, Time) VALUES
(11, 'for a teenage girl', 'complementary', 'persona', NOW() - INTERVAL 10 DAY),
(12, 'for a school student', 'complementary', 'persona', NOW() - INTERVAL 9 DAY),
(13, 'for a law professional', 'complementary', 'persona', NOW() - INTERVAL 8 DAY),
(14, 'for a passionate researcher', 'complementary', 'persona', NOW() - INTERVAL 7 DAY),
(15, 'for a busy executive', 'complementary', 'persona', NOW() - INTERVAL 6 DAY),
(16, 'for a retired person', 'complementary', 'persona', NOW() - INTERVAL 5 DAY),
(17, 'for a young family with children', 'complementary', 'persona', NOW() - INTERVAL 4 DAY),
(18, 'for a tech enthusiast', 'complementary', 'persona', NOW() - INTERVAL 3 DAY);

-- Populate Prompt table with complementary prompts for intent
INSERT INTO Prompt (PromptID, Content, Type, Category, Time) VALUES
(19, 'attending a database conference', 'complementary', 'intent', NOW() - INTERVAL 10 DAY),
(20, 'working on a term paper', 'complementary', 'intent', NOW() - INTERVAL 9 DAY),
(21, 'preparing a news report', 'complementary', 'intent', NOW() - INTERVAL 8 DAY),
(22, 'writing a love letter', 'complementary', 'intent', NOW() - INTERVAL 7 DAY),
(23, 'composing a formal email', 'complementary', 'intent', NOW() - INTERVAL 6 DAY),
(24, 'learning a new skill', 'complementary', 'intent', NOW() - INTERVAL 5 DAY),
(25, 'planning a wedding', 'complementary', 'intent', NOW() - INTERVAL 4 DAY),
(26, 'conducting academic research', 'complementary', 'intent', NOW() - INTERVAL 3 DAY);

-- Populate Prompt table with complementary prompts for location
INSERT INTO Prompt (PromptID, Content, Type, Category, Time) VALUES
(27, 'living in New Delhi', 'complementary', 'location', NOW() - INTERVAL 10 DAY),
(28, 'visiting New York city', 'complementary', 'location', NOW() - INTERVAL 9 DAY),
(29, 'in Bengaluru', 'complementary', 'location', NOW() - INTERVAL 8 DAY),
(30, 'in a remote mountain village', 'complementary', 'location', NOW() - INTERVAL 7 DAY),
(31, 'on a tropical beach', 'complementary', 'location', NOW() - INTERVAL 6 DAY),
(32, 'in ancient Rome', 'complementary', 'location', NOW() - INTERVAL 5 DAY),
(33, 'in a bustling metropolis', 'complementary', 'location', NOW() - INTERVAL 4 DAY),
(34, 'in a quiet suburban neighborhood', 'complementary', 'location', NOW() - INTERVAL 3 DAY);

-- Populate Prompt table with complementary prompts for interest/tone/style
INSERT INTO Prompt (PromptID, Content, Type, Category, Time) VALUES
(35, 'interested in data science', 'complementary', 'interest', NOW() - INTERVAL 10 DAY),
(36, 'who loves traveling', 'complementary', 'interest', NOW() - INTERVAL 9 DAY),
(37, 'who loves classical music', 'complementary', 'interest', NOW() - INTERVAL 8 DAY),
(38, 'passionate about environmental conservation', 'complementary', 'interest', NOW() - INTERVAL 7 DAY),
(39, 'interested in ancient history', 'complementary', 'interest', NOW() - INTERVAL 6 DAY),
(40, 'who enjoys gourmet cooking', 'complementary', 'interest', NOW() - INTERVAL 5 DAY),
(41, 'with a professional tone', 'complementary', 'tone', NOW() - INTERVAL 10 DAY),
(42, 'using a casual, friendly voice', 'complementary', 'tone', NOW() - INTERVAL 9 DAY),
(43, 'with an enthusiastic tone', 'complementary', 'tone', NOW() - INTERVAL 8 DAY),
(44, 'in a formal, academic tone', 'complementary', 'tone', NOW() - INTERVAL 7 DAY),
(45, 'in a concise bullet-point format', 'complementary', 'style', NOW() - INTERVAL 10 DAY),
(46, 'in a narrative story format', 'complementary', 'style', NOW() - INTERVAL 9 DAY),
(47, 'using technical language', 'complementary', 'style', NOW() - INTERVAL 8 DAY),
(48, 'with simple language a child could understand', 'complementary', 'style', NOW() - INTERVAL 7 DAY);

-- Create Tasks
INSERT INTO Task (TaskID, UserID, Title, Status, Time) VALUES
(1, 1, 'Plan vacation to Japan', 'completed', NOW() - INTERVAL 10 DAY),
(2, 1, 'Write blog post about AI trends', 'in_progress', NOW() - INTERVAL 9 DAY),
(3, 2, 'Document Python API', 'completed', NOW() - INTERVAL 8 DAY),
(4, 2, 'Draft email to client about project delay', 'completed', NOW() - INTERVAL 7 DAY),
(5, 3, 'Create vegetarian dinner recipe', 'in_progress', NOW() - INTERVAL 6 DAY),
(6, 3, 'Study guide for machine learning', 'not_started', NOW() - INTERVAL 5 DAY),
(7, 4, 'Marketing copy for new product launch', 'completed', NOW() - INTERVAL 4 DAY),
(8, 4, 'LinkedIn professional bio', 'in_progress', NOW() - INTERVAL 3 DAY),
(9, 5, 'Explain blockchain technology to beginners', 'completed', NOW() - INTERVAL 2 DAY),
(10, 5, 'Write scene set in ancient Egypt', 'not_started', NOW() - INTERVAL 1 DAY);

-- Link Tasks to Prompts
INSERT INTO Task_Prompt (TaskID, PromptID) VALUES
(1, 1), -- Plan vacation - Design travel itinerary
(2, 2), -- Blog post - Write a blog post about
(3, 3), -- Document API - Create documentation for
(4, 4), -- Draft email - Draft an email regarding
(5, 5), -- Create recipe - Generate a recipe for
(6, 6), -- Study guide - Create a study guide on
(7, 7), -- Marketing copy - Write marketing copy for
(8, 8), -- LinkedIn bio - Create a personal bio for
(9, 9), -- Explain blockchain - Explain the concept of
(10, 10); -- Ancient Egypt scene - Write a historical fiction scene about

-- Create Outputs for completed or in-progress tasks
INSERT INTO Output (OutputID, TaskID, Content, Time) VALUES
(1, 1, 'Day 1: Arrive in Tokyo. Visit Shinjuku and experience the bustling nightlife.\nDay 2: Explore Asakusa and visit the Senso-ji Temple.\nDay 3: Day trip to Hakone for hot springs and views of Mt. Fuji.\nDay 4: Train to Kyoto. Visit Kinkaku-ji (Golden Pavilion) and Fushimi Inari Shrine.\nDay 5: Explore Arashiyama Bamboo Grove and Monkey Park.\nDay 6: Day trip to Nara to see the famous deer and Todai-ji Temple.\nDay 7: Return to Tokyo. Last-minute shopping in Shibuya and farewell dinner.', NOW() - INTERVAL 9 DAY),
(2, 2, 'AI Trends to Watch in 2025\n\nIntroduction:\nArtificial Intelligence continues to evolve at a rapid pace, transforming industries and everyday life. In this post, we explore the most significant AI trends that are shaping our world in 2025.\n\nMultimodal AI Models:\nThe integration of text, image, audio, and video processing capabilities into unified AI models has reached new heights. These multimodal systems can now understand and generate content across different formats with remarkable coherence.\n\nAI for Scientific Discovery:\nResearchers are increasingly using AI to accelerate scientific discovery in fields ranging from drug development to materials science. AI systems are now capable of suggesting novel hypotheses and experimental designs.\n\nEthical AI Frameworks:\nAs AI becomes more pervasive, standardized ethical frameworks are emerging to guide responsible development and deployment. These frameworks address issues such as bias, fairness, and transparency.\n\nAI Accessibility:\nNew tools and platforms are making AI technology more accessible to non-technical users, enabling small businesses and individuals to leverage AI capabilities without specialized expertise.\n\nConclusion:\nThe democratization of AI is creating opportunities across sectors while also raising important questions about governance and regulation. Staying informed about these trends is essential for anyone looking to navigate our AI-augmented future.', NOW() - INTERVAL 8 DAY),
(3, 3, '# Python API Documentation\n\n## Getting Started\n\n### Installation\n```python\npip install example-api\n```\n\n### Basic Usage\n```python\nfrom example_api import Client\n\n# Initialize the client\nclient = Client(api_key="your_api_key")\n\n# Make a basic request\nresponse = client.get_data()\nprint(response)\n```\n\n## Core Functions\n\n### get_data()\nRetrieve the basic dataset.\n\n**Parameters:** None\n\n**Returns:** Dictionary containing the dataset\n\n### search(query, limit=10)\nSearch the database for specific items.\n\n**Parameters:**\n- query (str): Search term\n- limit (int, optional): Maximum number of results. Default is 10.\n\n**Returns:** List of matching items\n\n### create_item(data)\nCreate a new item in the database.\n\n**Parameters:**\n- data (dict): Item data\n\n**Returns:** Dictionary containing the created item\n\n## Error Handling\n\nThe API uses standard HTTP response codes. Errors (4xx, 5xx) are returned as JSON with an error message.\n\n```python\ntry:\n    response = client.get_data()\nexcept APIError as e:\n    print(f"Error: {e.message}")\n```\n\n## Rate Limiting\n\nRequests are limited to 100 per minute per API key.', NOW() - INTERVAL 7 DAY),
(4, 4, 'Subject: Update Regarding Project Timeline Adjustment\n\nDear [Client Name],\n\nI hope this email finds you well. I am writing to inform you about a necessary adjustment to our project timeline.\n\nDue to some unexpected technical challenges we\'ve encountered with the integration phase, we need to extend the delivery date by two weeks. Our team has been working diligently to resolve these issues, but we require additional time to ensure the quality and functionality of the final deliverable meets our high standards and your expectations.\n\nThe new projected completion date is [New Date]. We have already implemented measures to minimize any further delays, including allocating additional resources to the project.\n\nI would like to schedule a brief call to discuss these changes in more detail and answer any questions you may have. Please let me know your availability for the coming week.\n\nWe appreciate your understanding and continued partnership.\n\nBest regards,\n\n[Your Name]\n[Your Position]\n[Contact Information]', NOW() - INTERVAL 6 DAY),
(5, 5, '# Mediterranean Quinoa Bowl with Roasted Vegetables\n\n## Ingredients\n- 1 cup quinoa, rinsed\n- 2 cups vegetable broth\n- 1 zucchini, diced\n- 1 red bell pepper, diced\n- 1 yellow bell pepper, diced\n- 1 small eggplant, diced\n- 1 red onion, sliced\n- 3 tablespoons olive oil\n- 2 teaspoons dried oregano\n- 1 teaspoon ground cumin\n- Salt and pepper to taste\n- 1/2 cup cherry tomatoes, halved\n- 1/4 cup kalamata olives, pitted and halved\n- 1/2 cup crumbled feta cheese\n- 2 tablespoons fresh lemon juice\n- 1/4 cup fresh parsley, chopped\n\n## Instructions\n1. Preheat oven to 425°F (220°C).\n2. In a medium saucepan, combine quinoa and vegetable broth. Bring to a boil, then reduce heat to low, cover, and simmer for 15 minutes until liquid is absorbed. Remove from heat and let stand for 5 minutes, then fluff with a fork.\n3. On a large baking sheet, toss zucchini, bell peppers, eggplant, and red onion with olive oil, oregano, cumin, salt, and pepper.\n4. Spread vegetables in a single layer and roast for 20-25 minutes, stirring halfway through, until tender and slightly caramelized.\n5. In a large bowl, combine cooked quinoa, roasted vegetables, cherry tomatoes, and olives.\n6. Drizzle with lemon juice and toss to combine.\n7. Top with crumbled feta cheese and chopped parsley before serving.\n\n## Nutritional Information\n- Calories: 380 per serving\n- Protein: 12g\n- Carbohydrates: 45g\n- Fat: 18g\n- Fiber: 7g\n\nServes 4', NOW() - INTERVAL 5 DAY),
(6, 7, '# Product Launch: UltraTrack Fitness Smart Band\n\n**Transform Your Fitness Journey with Precision**\n\nIntroducing the UltraTrack Fitness Smart Band – where cutting-edge technology meets sleek design to revolutionize how you monitor your health and achieve your fitness goals.\n\n## Unparalleled Accuracy When It Matters Most\n\nEquipped with our proprietary TruSense™ technology, the UltraTrack delivers the most accurate heart rate, sleep, and activity tracking in its class. When every heartbeat and step counts, why settle for estimates?\n\n## Beyond Basic Tracking\n\n- **Adaptive Coaching**: Personalized workout recommendations that evolve as you improve\n- **Comprehensive Sleep Analysis**: Track light, deep, and REM sleep cycles with actionable insights\n- **Stress Management**: Monitor and manage stress levels with guided breathing exercises\n- **14-Day Battery Life**: Keep going without constant recharging interruptions\n\n## Seamless Integration Into Your Digital Life\n\nThe UltraTrack companion app doesn\'t just collect data – it connects with your favorite fitness apps, music services, and smart home devices to create a truly integrated wellness ecosystem.\n\n## Early Bird Special\n\nBe among the first to experience the future of fitness tracking. Pre-order today and receive:\n- 20% off the retail price\n- Exclusive access to premium coaching content\n- Extended 3-year warranty\n\n**Launch Date: June 15, 2025**\nPre-orders start May 15th at ultratrack.com\n\n*Your fitness journey. Elevated.*', NOW() - INTERVAL 3 DAY),
(7, 9, '# Understanding Blockchain Technology: A Beginner\'s Guide\n\nImagine a digital notebook that everyone in a class can see. When someone writes something in it, everyone\'s copy gets updated automatically. No one can erase or change past entries without everyone noticing, and no single person controls the notebook. This is the basic idea behind blockchain.\n\n## What is Blockchain?\n\nBlockchain is a system for recording information in a way that makes it difficult or impossible to change, hack, or cheat the system. It\'s essentially a digital ledger of transactions that is duplicated and distributed across an entire network of computer systems.\n\n## Key Features of Blockchain\n\n1. **Decentralization**: No single person or organization has control. The network is maintained by many computers (nodes) around the world.\n\n2. **Transparency**: All transactions are visible to anyone on the network. While the identity of participants may be anonymous, their activities are public.\n\n3. **Immutability**: Once information is recorded on the blockchain, it is extremely difficult to change. This is because each block contains a unique code (hash) that depends on the previous block\'s content.\n\n4. **Security**: The decentralized and cryptographic nature of blockchain makes it highly secure against tampering and fraud.\n\n## How Does Blockchain Work?\n\n1. **Someone requests a transaction** (such as sending cryptocurrency or recording data).\n\n2. **The transaction is broadcast to a network** of computers called nodes.\n\n3. **The network validates the transaction** using algorithms.\n\n4. **The verified transaction is combined with other transactions** to create a new block of data.\n\n5. **The new block is added to the existing blockchain** in a way that is permanent and unalterable.\n\n6. **The transaction is complete**.\n\n## Applications Beyond Cryptocurrency\n\nWhile blockchain technology is most famous for powering cryptocurrencies like Bitcoin, its potential applications are vast:\n\n- **Supply Chain Tracking**: Recording the journey of products from manufacturer to consumer.\n- **Smart Contracts**: Self-executing contracts with the terms written into code.\n- **Voting Systems**: Secure and transparent electoral systems.\n- **Identity Verification**: Protecting personal information and preventing identity theft.\n- **Healthcare Records**: Secure sharing of medical information between approved providers.', NOW() - INTERVAL 2 DAY);

-- Add some ratings
INSERT INTO Rating (RatingID, UserID, Target, TargetID, Score, Time) VALUES
(1, 1, 'Output', 1, 5, NOW() - INTERVAL 9 DAY),
(2, 1, 'Prompt', 1, 4, NOW() - INTERVAL 9 DAY),
(3, 2, 'Output', 3, 5, NOW() - INTERVAL 7 DAY),
(4, 2, 'Prompt', 3, 5, NOW() - INTERVAL 7 DAY),
(5, 3, 'Output', 5, 4, NOW() - INTERVAL 5 DAY),
(6, 3, 'Prompt', 5, 3, NOW() - INTERVAL 5 DAY),
(7, 4, 'Output', 6, 5, NOW() - INTERVAL 3 DAY),
(8, 4, 'Prompt', 7, 5, NOW() - INTERVAL 3 DAY),
(9, 5, 'Output', 7, 5, NOW() - INTERVAL 2 DAY),
(10, 5, 'Prompt', 9, 4, NOW() - INTERVAL 2 DAY);