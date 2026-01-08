#!/usr/bin/env python3
"""
Guide to educational datasets you can use for your AI project
"""

def show_math_datasets():
    """Show available math datasets"""
    
    print("🧮 Math Datasets You Can Use")
    print("=" * 50)
    
    datasets = [
        {
            "name": "MATH Dataset",
            "description": "High school math problems with step-by-step solutions",
            "size": "12,500 problems",
            "topics": "Algebra, Geometry, Pre-calculus, Calculus",
            "source": "Hugging Face: hendrycks/competition_math",
            "format": "Problem + Solution + Reasoning"
        },
        {
            "name": "GSM8K",
            "description": "Grade school math word problems",
            "size": "8,000 problems", 
            "topics": "Arithmetic, Word problems",
            "source": "Hugging Face: openai/gsm8k",
            "format": "Question + Answer + Steps"
        },
        {
            "name": "MAWPS",
            "description": "Math word problems with multiple solution methods",
            "size": "2,000+ problems",
            "topics": "Word problems, Multiple approaches",
            "source": "Research dataset",
            "format": "Problem + Multiple solutions"
        },
        {
            "name": "Ape210K",
            "description": "Chinese math problems (can be translated)",
            "size": "210,000 problems",
            "topics": "All math levels",
            "source": "Hugging Face: liyucheng/Ape210K",
            "format": "Problem + Answer"
        }
    ]
    
    for dataset in datasets:
        print(f"\n📊 {dataset['name']}")
        print(f"Description: {dataset['description']}")
        print(f"Size: {dataset['size']}")
        print(f"Topics: {dataset['topics']}")
        print(f"Source: {dataset['source']}")
        print(f"Format: {dataset['format']}")

def show_science_datasets():
    """Show available science datasets"""
    
    print("\n🔬 Science Datasets You Can Use")
    print("=" * 50)
    
    datasets = [
        {
            "name": "SciQ",
            "description": "Science questions with multiple choice answers",
            "size": "13,679 questions",
            "topics": "Physics, Chemistry, Biology, Earth Science",
            "source": "Hugging Face: allenai/sciq",
            "format": "Question + 4 options + Answer + Explanation"
        },
        {
            "name": "ARC Dataset",
            "description": "AI2 Reasoning Challenge - science questions",
            "size": "7,787 questions",
            "topics": "Elementary science, Reasoning",
            "source": "Hugging Face: allenai/ai2_arc",
            "format": "Question + Multiple choice + Answer"
        },
        {
            "name": "OpenBookQA",
            "description": "Science questions requiring external knowledge",
            "size": "5,957 questions",
            "topics": "Science facts, Reasoning",
            "source": "Hugging Face: allenai/openbook_qa",
            "format": "Question + Answer + Supporting facts"
        },
        {
            "name": "CommonsenseQA",
            "description": "Questions requiring commonsense reasoning",
            "size": "12,102 questions",
            "topics": "Commonsense, Science concepts",
            "source": "Hugging Face: commonsense_qa",
            "format": "Question + Multiple choice + Answer"
        }
    ]
    
    for dataset in datasets:
        print(f"\n📊 {dataset['name']}")
        print(f"Description: {dataset['description']}")
        print(f"Size: {dataset['size']}")
        print(f"Topics: {dataset['topics']}")
        print(f"Source: {dataset['source']}")
        print(f"Format: {dataset['format']}")

def show_language_datasets():
    """Show available language learning datasets"""
    
    print("\n📝 Language Learning Datasets")
    print("=" * 50)
    
    datasets = [
        {
            "name": "SQuAD",
            "description": "Reading comprehension questions",
            "size": "100,000+ questions",
            "topics": "Reading comprehension, English",
            "source": "Hugging Face: squad",
            "format": "Passage + Question + Answer"
        },
        {
            "name": "CoQA",
            "description": "Conversational question answering",
            "size": "8,000+ conversations",
            "topics": "Conversational AI, Reading",
            "source": "Hugging Face: coqa",
            "format": "Passage + Questions + Answers"
        },
        {
            "name": "QuAC",
            "description": "Question Answering in Context",
            "size": "14,000+ questions",
            "topics": "Contextual understanding",
            "source": "Research dataset",
            "format": "Context + Questions + Answers"
        }
    ]
    
    for dataset in datasets:
        print(f"\n📊 {dataset['name']}")
        print(f"Description: {dataset['description']}")
        print(f"Size: {dataset['size']}")
        print(f"Topics: {dataset['topics']}")
        print(f"Source: {dataset['source']}")
        print(f"Format: {dataset['format']}")

def show_history_datasets():
    """Show available history datasets"""
    
    print("\n📚 History Datasets You Can Use")
    print("=" * 50)
    
    datasets = [
        {
            "name": "HistoryQA",
            "description": "Historical question answering",
            "size": "1,000+ questions",
            "topics": "World history, US history",
            "source": "Research dataset",
            "format": "Question + Answer + Context"
        },
        {
            "name": "WikiQA",
            "description": "Questions from Wikipedia articles",
            "size": "3,000+ questions",
            "topics": "General knowledge, History",
            "source": "Research dataset",
            "format": "Question + Answer + Source"
        }
    ]
    
    for dataset in datasets:
        print(f"\n📊 {dataset['name']}")
        print(f"Description: {dataset['description']}")
        print(f"Size: {dataset['size']}")
        print(f"Topics: {dataset['topics']}")
        print(f"Source: {dataset['source']}")
        print(f"Format: {dataset['format']}")

def show_free_resources():
    """Show free educational resources you can use"""
    
    print("\n🆓 Free Educational Resources")
    print("=" * 50)
    
    resources = [
        {
            "name": "Khan Academy API",
            "description": "Access to Khan Academy content",
            "topics": "All subjects",
            "access": "API access",
            "cost": "Free"
        },
        {
            "name": "OpenStax Textbooks",
            "description": "Open source textbooks",
            "topics": "Math, Science, History",
            "access": "Download PDFs",
            "cost": "Free"
        },
        {
            "name": "Coursera Course Data",
            "description": "Course materials and quizzes",
            "topics": "All subjects",
            "access": "Public datasets",
            "cost": "Free"
        },
        {
            "name": "edX Course Data",
            "description": "University course content",
            "topics": "Higher education",
            "access": "Public datasets",
            "cost": "Free"
        },
        {
            "name": "Wikipedia Educational Content",
            "description": "Educational articles",
            "topics": "All subjects",
            "access": "API access",
            "cost": "Free"
        }
    ]
    
    for resource in resources:
        print(f"\n📚 {resource['name']}")
        print(f"Description: {resource['description']}")
        print(f"Topics: {resource['topics']}")
        print(f"Access: {resource['access']}")
        print(f"Cost: {resource['cost']}")

def show_how_to_use():
    """Show how to integrate these datasets"""
    
    print("\n🔧 How to Use These Datasets")
    print("=" * 50)
    
    steps = [
        "1. Choose a dataset that matches your needs",
        "2. Download from Hugging Face or research source",
        "3. Convert to your dataset format",
        "4. Add to your dataset service",
        "5. Test with your AI system",
        "6. Expand gradually"
    ]
    
    for step in steps:
        print(step)
    
    print("\n📝 Example Integration:")
    print("""
# Download dataset
from datasets import load_dataset
dataset = load_dataset("hendrycks/competition_math")

# Convert to your format
for item in dataset['train']:
    problem = {
        "id": f"math_{item['problem']}",
        "question": item['problem'],
        "difficulty": "intermediate",
        "topic": "algebra",
        "solution": {
            "steps": item['solution'].split('\\n'),
            "answer": extract_answer(item['solution']),
            "explanation": item['solution']
        }
    }
    """)

def main():
    """Run the complete dataset guide"""
    
    print("📚 Educational Dataset Sources Guide")
    print("=" * 60)
    
    show_math_datasets()
    show_science_datasets()
    show_language_datasets()
    show_history_datasets()
    show_free_resources()
    show_how_to_use()
    
    print("\n🎯 Recommendations:")
    print("1. Start with MATH dataset (most comprehensive)")
    print("2. Add SciQ for science questions")
    print("3. Use Khan Academy API for additional content")
    print("4. Build your own datasets for specific needs")
    print("5. Test with real users to see what they ask")

if __name__ == "__main__":
    main()





