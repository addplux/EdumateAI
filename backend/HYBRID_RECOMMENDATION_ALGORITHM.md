# Hybrid Recommendation Algorithm

## Overview

The app uses a **Hybrid Recommendation System** that combines **Content Filtering** and **Decision Tree** algorithms to provide personalized course recommendations and learning path suggestions.

## Algorithms Implemented

### 1. Content Filtering Algorithm

**Purpose**: Recommends courses based on similarity to user's preferences and past behavior.

**How it works**:
- Analyzes user profile (categories, difficulty level, interests, topics studied)
- Calculates similarity scores between user preferences and course features
- Uses weighted feature matching:
  - **Category** (30% weight): Matches user's preferred course categories
  - **Difficulty Level** (25% weight): Matches or slightly advances user's level
  - **Tags/Keywords** (20% weight): Matches topics and interests
  - **Description** (15% weight): Text similarity using keyword matching
  - **Duration** (10% weight): Matches user's preferred course duration

**Features**:
- Considers user's enrolled categories
- Matches difficulty level (prefers same or one level above)
- Keyword matching from course descriptions
- Duration preference matching

### 2. Decision Tree Algorithm

**Purpose**: Makes learning path decisions based on user performance and learning patterns.

**Decision Nodes**:

1. **Level Advancement Decision**
   - Checks if user should advance to next difficulty level
   - Criteria:
     - Completion rate ≥ threshold (70-80% depending on level)
     - Minimum sessions completed (5-15 depending on level)
     - Topic mastery rate ≥ 70%

2. **Topics to Improve Decision**
   - Identifies weak topics from performance data
   - Prioritizes topics with low mastery scores
   - Considers recent performance trends

3. **Next Learning Step Decision**
   - `advance_to_[level]`: User is ready for next level
   - `practice_weak_topics`: Focus on improving weaknesses
   - `explore_new_topics`: User is progressing well, suggest new content
   - `continue_current_level`: Continue building foundations

4. **Course Type Recommendation**
   - `practice`: For weak topics
   - `introductory`: For new users
   - `intermediate`: Standard progression
   - `advanced`: For users ready for challenges

**Decision Rules**:

| Level | Completion Threshold | Sessions Threshold | Next Level |
|-------|---------------------|-------------------|------------|
| Beginner | 70% | 5 sessions | Intermediate |
| Intermediate | 75% | 10 sessions | Advanced |
| Advanced | 80% | 15 sessions | Advanced |

### 3. Hybrid Algorithm

**Purpose**: Combines both algorithms for optimal recommendations.

**How it works**:
1. **Content Filtering** generates initial recommendations based on similarity (60% weight)
2. **Decision Tree** filters and adjusts scores based on learning path (40% weight)
3. **Hybrid Score** = (0.6 × Content Score) + (0.4 × Decision Tree Score × Confidence)

**Features**:
- Filters content recommendations using decision tree decisions
- Boosts courses matching weak topics
- Adjusts scores based on level advancement readiness
- Provides learning path suggestions
- Returns confidence scores for recommendations

## Integration

### API Endpoint

**GET `/api/v1/home/recommendations`**

**Response Format**:
```json
{
  "recommended_courses": [
    {
      "id": "course_id",
      "title": "Course Title",
      "description": "Course description",
      "category": "Programming",
      "difficulty_level": "intermediate",
      "estimated_duration": 60,
      "recommendation_score": 0.85,
      "recommendation_reason": "Matches your interests and learning style. Helps improve: React Hooks"
    }
  ],
  "algorithm_info": {
    "hybrid_algorithm_used": true,
    "content_filtering_used": true,
    "decision_tree_used": true,
    "learning_path": {
      "next_step": "advance_to_intermediate",
      "recommended_course_type": "intermediate",
      "topics_to_focus": ["react_hooks", "state_management"],
      "should_advance_level": true,
      "reasoning": "You've mastered the current level and are ready to advance."
    }
  }
}
```

## Usage in App

The hybrid algorithm is automatically used when:
1. User views dashboard recommendations
2. User requests personalized course suggestions
3. System generates learning path suggestions

## Algorithm Status

✅ **Content Filtering Algorithm**: **ACTIVE**
- Implemented in `ContentFilteringAlgorithm` class
- Calculates similarity scores based on user profile and course features
- Used for initial course recommendations

✅ **Decision Tree Algorithm**: **ACTIVE**
- Implemented in `DecisionTreeAlgorithm` class
- Makes learning path decisions based on performance
- Determines level advancement, topic focus, and next steps

✅ **Hybrid Algorithm**: **ACTIVE**
- Implemented in `HybridRecommendationService` class
- Combines both algorithms with weighted scoring
- Integrated into `/api/v1/home/recommendations` endpoint

## Performance Metrics

The algorithms provide:
- **Personalization**: Recommendations tailored to each user's preferences and performance
- **Learning Path Guidance**: Suggests next steps based on progress
- **Adaptive Difficulty**: Adjusts recommendations based on user's current level
- **Weakness Targeting**: Focuses on areas needing improvement
- **Confidence Scores**: Indicates how well recommendations match user's needs

## Testing

To test the algorithms:

1. **Check Algorithm Status**:
   ```bash
   # The algorithms are active when recommendations endpoint is called
   GET /api/v1/home/recommendations
   ```

2. **Verify Algorithm Usage**:
   - Check `algorithm_info` in response
   - Verify `hybrid_algorithm_used: true`
   - Verify `content_filtering_used: true`
   - Verify `decision_tree_used: true`

3. **Test with Different User Profiles**:
   - New users (no data): Fallback to simple filtering
   - Users with some data: Hybrid algorithm with lower confidence
   - Users with extensive data: Full hybrid algorithm with high confidence

## Files

- **Algorithm Implementation**: `backend/app/services/recommendation_service.py`
- **API Integration**: `backend/app/api/v1/endpoints/home.py`
- **Analytics Integration**: `backend/app/services/student_analytics_service.py`

## Future Enhancements

- Add collaborative filtering (user-user similarity)
- Machine learning model for better predictions
- A/B testing for algorithm weights
- Real-time algorithm performance monitoring
- User feedback loop for improving recommendations

