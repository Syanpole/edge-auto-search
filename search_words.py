"""
Search Words Generator
Generates random search queries for Bing searches
"""

import random

# Categories of search terms
TOPICS = [
    # Technology
    "latest smartphone features", "best laptop 2026", "AI technology news",
    "cloud computing benefits", "cybersecurity tips", "5G network speed",
    "quantum computing explained", "blockchain technology", "smart home devices",
    "electric car reviews", "drone technology", "virtual reality games",
    
    # Science
    "space exploration news", "climate change facts", "renewable energy sources",
    "marine biology facts", "astronomy discoveries", "physics theories",
    "chemistry experiments", "biology research", "geology formations",
    "weather patterns today", "environmental conservation", "scientific breakthroughs",
    
    # Health
    "healthy eating tips", "exercise routines", "mental health awareness",
    "sleep improvement tips", "vitamin benefits", "yoga for beginners",
    "meditation techniques", "nutrition facts", "fitness tracking apps",
    "healthy recipes easy", "stress management", "wellness tips daily",
    
    # Entertainment
    "top movies 2026", "best TV shows streaming", "popular music artists",
    "video game releases", "book recommendations", "celebrity news today",
    "concert tickets online", "movie reviews latest", "streaming platforms comparison",
    "podcast recommendations", "art exhibitions", "theater performances",
    
    # Travel
    "best travel destinations", "budget travel tips", "hotel booking deals",
    "flight comparison sites", "travel insurance guide", "vacation packages",
    "road trip planning", "travel photography tips", "adventure travel ideas",
    "beach resorts reviews", "mountain hiking trails", "city tours guide",
    
    # Food
    "easy dinner recipes", "baking tips beginners", "international cuisine",
    "restaurant reviews near me", "cooking techniques", "meal prep ideas",
    "healthy snack options", "dessert recipes simple", "food delivery apps",
    "vegetarian meal ideas", "grilling tips summer", "breakfast recipes quick",
    
    # Sports
    "football scores today", "basketball highlights", "tennis tournaments",
    "soccer world cup", "Olympic games news", "golf tips beginners",
    "swimming techniques", "running marathon training", "cycling routes",
    "fitness equipment reviews", "sports betting odds", "extreme sports",
    
    # Education
    "online learning platforms", "study tips students", "language learning apps",
    "coding tutorials free", "math help online", "history facts interesting",
    "geography quiz online", "science experiments kids", "art classes online",
    "music lessons free", "writing tips creative", "research paper help",
    
    # Business
    "stock market news", "cryptocurrency prices", "investment strategies",
    "small business ideas", "marketing tips digital", "leadership skills",
    "remote work tools", "project management apps", "startup funding",
    "e-commerce platforms", "business news today", "career development tips",
    
    # Home & Garden
    "home decoration ideas", "gardening tips spring", "DIY projects easy",
    "furniture shopping online", "kitchen renovation ideas", "bathroom design",
    "landscaping ideas backyard", "plant care indoor", "home organization tips",
    "cleaning hacks house", "smart home setup", "energy saving tips home"
]

# Additional modifiers to make searches more varied
MODIFIERS = [
    "best", "top", "how to", "what is", "why", "when", "where",
    "guide", "tutorial", "tips", "review", "comparison", "vs",
    "latest", "new", "2026", "easy", "quick", "simple", "advanced"
]

RANDOM_WORDS = [
    "apple", "banana", "computer", "diamond", "elephant", "forest",
    "guitar", "horizon", "island", "jungle", "kitchen", "lemon",
    "mountain", "notebook", "ocean", "penguin", "question", "rainbow",
    "sunset", "tornado", "umbrella", "volcano", "waterfall", "xylophone",
    "yellow", "zebra", "airplane", "butterfly", "chocolate", "dinosaur"
]


def get_random_search_term():
    """Generate a random search term"""
    choice = random.randint(1, 10)
    
    if choice <= 6:
        # Use predefined topics (60% chance)
        return random.choice(TOPICS)
    elif choice <= 8:
        # Combine modifier with random word (20% chance)
        modifier = random.choice(MODIFIERS)
        word = random.choice(RANDOM_WORDS)
        return f"{modifier} {word}"
    else:
        # Generate completely random combination (20% chance)
        words = random.sample(RANDOM_WORDS, random.randint(2, 4))
        return " ".join(words)


def get_search_terms(count):
    """Generate a list of unique search terms"""
    terms = set()
    while len(terms) < count:
        terms.add(get_random_search_term())
    return list(terms)


if __name__ == "__main__":
    # Test the generator
    print("Sample search terms:")
    for term in get_search_terms(10):
        print(f"  - {term}")
