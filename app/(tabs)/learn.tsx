import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, TextInput } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Search, Filter, Code, Terminal, Globe, GraduationCap, BookOpen, Database, BookOpen as Book, CirclePlay as PlayCircle, Shield, Target, AlertTriangle, Lock } from 'lucide-react-native';
import { router, useFocusEffect } from 'expo-router';
import { apiFetch } from '../utils/api';

interface Course {
  id: string;
  title: string;
  description: string;
  duration: string;
  lessons: number;
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced';
  category: string;
  progress: number;
  icon: React.ComponentType<any>;
  color: string;
  locked: boolean;
}

interface Category {
  id: string;
  name: string;
  icon: React.ComponentType<any>;
  courseCount: number;
  color: string;
}

export default function Learn() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [serverCourses, setServerCourses] = useState<any[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [courseProgress, setCourseProgress] = useState<Record<string, number>>({});

  useEffect(() => {
    (async () => {
      try {
        setLoadError(null);
        const data = await apiFetch<any[]>('/learn/courses');
        setServerCourses(Array.isArray(data) ? data : []);
      } catch (e: any) {
        // unauthenticated or server not available – keep local sample
        setLoadError(e?.message || '');
      }
    })();
  }, []);

  // Load course progress from backend when courses are loaded
  useEffect(() => {
    if (serverCourses.length > 0) {
      loadCourseProgress();
    }
  }, [serverCourses]);

  // Refresh progress when screen comes into focus (e.g., returning from video player)
  useFocusEffect(
    React.useCallback(() => {
      loadCourseProgress();
    }, [])
  );

  const loadCourseProgress = async () => {
    try {
      // First, get all courses from the API
      const courses = await apiFetch<any[]>('/learn/courses');
      const progressData: Record<string, number> = {};

      // Load progress for each course returned from API
      if (Array.isArray(courses) && courses.length > 0) {
        for (const course of courses) {
          const courseId = course.id || course.course_id;
          if (!courseId) continue;

          try {
            const progress = await apiFetch<{ progress_percentage: number }>(`/progress/course/${courseId}`);
            progressData[courseId] = progress.progress_percentage || 0;
          } catch (error) {
            // If progress not found, default to 0
            progressData[courseId] = 0;
          }
        }
      }

      setCourseProgress(progressData);
    } catch (error) {
      console.error('Error loading course progress:', error);
      // Set empty progress if loading fails
      setCourseProgress({});
    }
  };

  // Handle course start - open video for courses with video content
  const handleStartCourse = (course: Course) => {
    if (course.locked) return;

    // Map courses to their YouTube videos
    let videoId = '';
    let lessonTitle = '';

    // JavaScript Fundamentals course
    if (course.id === '1' || course.title.includes('JavaScript') || course.title.includes('Javascript')) {
      videoId = 'PkZNo7MFNFg';
      lessonTitle = 'JavaScript Programming - Full Course';
    }
    // React Native Basics course
    else if (course.id === '2' || course.title.includes('React Native')) {
      videoId = 'bMknfKXIFA8';
      lessonTitle = 'React Native Tutorial for Beginners';
    }
    // Node.js & Express course
    else if (course.id === '3' || course.title.includes('Node.js') || course.title.includes('Express')) {
      videoId = 'Oe421EPjeBE';
      lessonTitle = 'Node.js and Express.js - Full Course';
    }
    // Data Structures course
    else if (course.id === '4' || course.title.includes('Data Structures')) {
      videoId = 'CBYHwZcbD-s';
      lessonTitle = 'Introduction to Data Structures in Python';
    }
    // Advanced React Patterns course
    else if (course.id === '5' || course.title.includes('Advanced React')) {
      videoId = 'SqcY0GlETPk';
      lessonTitle = 'React Tutorial for Beginners';
    }

    // If video is available, open video player
    if (videoId) {
      router.push({
        pathname: '/(tabs)/video-player',
        params: {
          videoId,
          courseId: course.id,
          courseTitle: course.title,
          lessonTitle
        }
      });
    } else {
      // Other courses - could navigate to lesson list or content
      console.log(`Starting course: ${course.title}`);
    }
  };

  const categories: Category[] = [
    { id: 'all', name: 'All', icon: BookOpen, courseCount: 24, color: '#64748b' },
    { id: 'web', name: '🌐 Web Development', icon: Code, courseCount: 8, color: '#1e3a8a' },
    { id: 'mobile', name: '📱 Mobile Development', icon: Terminal, courseCount: 6, color: '#00A896' },
    { id: 'backend', name: '⚙️ Backend Development', icon: Database, courseCount: 4, color: '#FF6B35' },
    { id: 'algorithms', name: '🧠 Algorithms & Data Structures', icon: Target, courseCount: 6, color: '#8B5CF6' },
  ];

  const courses: Course[] = serverCourses.length > 0
    ? serverCourses.map((c: any, idx: number) => ({
      id: c.id,
      title: c.title,
      description: c.description ?? 'No description provided',
      duration: `${Math.max(1, c.estimated_duration ?? 60)} min`,
      lessons: c.lessons_count ?? 0,
      difficulty: ((c.difficulty_level ?? 'beginner') as string).toLowerCase() === 'advanced'
        ? 'Advanced'
        : ((c.difficulty_level ?? 'beginner') as string).toLowerCase() === 'intermediate'
          ? 'Intermediate'
          : 'Beginner',
      category: c.category ?? 'general',
      progress: Math.round(c.progress_percentage ?? 0),
      icon: [Shield, Globe, Target, Database, AlertTriangle][idx % 5],
      color: ['#1e3a8a', '#00A896', '#FF6B35', '#8B5CF6', '#64748b'][idx % 5],
      locked: c.is_published === false,
    }))
    : [
      {
        id: '1',
        title: '🌐 JavaScript Fundamentals',
        description: 'Master JavaScript basics, variables, functions, and DOM manipulation 💻',
        duration: '3 hours 15 minutes',
        lessons: 15,
        difficulty: 'Beginner',
        category: 'web',
        progress: 0,
        icon: Code,
        color: '#1e3a8a',
        locked: false,
        hasLessons: true
      },
      {
        id: '2',
        title: '📱 React Native Basics',
        description: 'Build mobile apps with React Native framework 📲',
        duration: '4 hours 30 minutes',
        lessons: 18,
        difficulty: 'Beginner',
        category: 'mobile',
        progress: 0,
        icon: Terminal,
        color: '#00A896',
        locked: false,
        hasLessons: true
      },
      {
        id: '3',
        title: '⚙️ Node.js & Express',
        description: 'Create server-side applications and APIs 🔧',
        duration: '3 hours 45 minutes',
        lessons: 'Video Course',
        difficulty: 'Intermediate',
        category: 'backend',
        progress: 0,
        icon: Database,
        color: '#FF6B35',
        locked: false,
        hasLessons: false
      },
      {
        id: '4',
        title: '🧠 Data Structures',
        description: 'Master arrays, linked lists, trees, and algorithms 🎯',
        duration: '5 hours 20 minutes',
        lessons: 'Video Course',
        difficulty: 'Beginner',
        category: 'algorithms',
        progress: 0,
        icon: Target,
        color: '#8B5CF6',
        locked: false,
        hasLessons: false
      },
      {
        id: '5',
        title: '🚀 Advanced React Patterns',
        description: 'Learn advanced React concepts, hooks, and performance optimization ⚡',
        duration: '8 hours 15 minutes',
        lessons: 'Video Course',
        difficulty: 'Advanced',
        category: 'web',
        progress: 0,
        icon: Shield,
        color: '#FF6B35',
        locked: true,
        hasLessons: false
      },
    ];

  const filteredCourses = courses.filter(course => {
    const matchesSearch = course.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      course.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || course.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const renderCategoryChip = (category: Category) => (
    <TouchableOpacity
      key={category.id}
      style={[
        styles.categoryChip,
        selectedCategory === category.id && { backgroundColor: category.color + '15' }
      ]}
      onPress={() => setSelectedCategory(category.id)}
    >
      <category.icon
        size={16}
        color={selectedCategory === category.id ? category.color : '#64748b'}
      />
      <Text style={[
        styles.categoryChipText,
        selectedCategory === category.id && { color: category.color, fontWeight: '600' }
      ]}>
        {category.name} ({category.courseCount})
      </Text>
    </TouchableOpacity>
  );

  const renderCourseCard = (course: Course) => (
    <TouchableOpacity
      key={course.id}
      style={[styles.courseCard, course.locked && styles.courseCardLocked]}
    >
      <LinearGradient
        colors={course.locked ? ['#f1f5f9', '#f8fafc'] : [course.color + '08', '#ffffff']}
        style={styles.courseCardGradient}
      >
        <View style={styles.courseCardHeader}>
          <View style={[styles.courseCardIcon, { backgroundColor: course.locked ? '#e2e8f0' : course.color + '15' }]}>
            {course.locked ? (
              <Lock size={20} color="#94a3b8" />
            ) : (
              <course.icon size={20} color={course.color} />
            )}
          </View>
          <View style={[styles.difficultyBadge, {
            backgroundColor: course.locked ? '#e2e8f0' : course.color + '15'
          }]}>
            <Text style={[styles.difficultyText, {
              color: course.locked ? '#94a3b8' : course.color
            }]}>
              {course.difficulty}
            </Text>
          </View>
        </View>

        <Text style={[styles.courseCardTitle, course.locked && styles.courseCardTitleLocked]}>
          {course.title}
        </Text>
        <Text style={[styles.courseCardDescription, course.locked && styles.courseCardDescriptionLocked]}>
          {course.description}
        </Text>

        <View style={styles.courseCardMeta}>
          <Text style={[styles.courseCardMetaText, course.locked && styles.courseCardMetaTextLocked]}>
            {course.duration} • {course.lessons} lessons
          </Text>
        </View>

        {!course.locked && (courseProgress[course.id] || 0) > 0 && (
          <View style={styles.courseCardProgress}>
            <View style={styles.progressBarContainer}>
              <View
                style={[styles.progressBar, { width: `${courseProgress[course.id] || 0}%`, backgroundColor: course.color }]}
              />
            </View>
            <Text style={styles.progressText}>{courseProgress[course.id] || 0}% complete</Text>
          </View>
        )}

        {!course.locked && (
          <View style={styles.courseButtons}>
            <TouchableOpacity
              style={[styles.startButton, { backgroundColor: course.color }]}
              onPress={() => handleStartCourse(course)}
            >
              <PlayCircle size={16} color="#ffffff" />
              <Text style={styles.startButtonText}>
                {(courseProgress[course.id] || 0) > 0 ? 'Continue' : 'Start Course'}
              </Text>
            </TouchableOpacity>

            {course.hasLessons && (
              <TouchableOpacity
                style={[styles.lessonsButton, { borderColor: course.color }]}
                onPress={() => router.push({
                  pathname: '/(tabs)/lesson-list',
                  params: {
                    courseId: course.id,
                    courseTitle: course.title
                  }
                })}
              >
                <BookOpen size={16} color={course.color} />
                <Text style={[styles.lessonsButtonText, { color: course.color }]}>
                  View Lessons
                </Text>
              </TouchableOpacity>
            )}

            <TouchableOpacity
              style={[styles.practiceButton, { borderColor: course.color }]}
              onPress={() => router.push('/(tabs)/tutor')}
            >
              <Code size={16} color={course.color} />
              <Text style={[styles.practiceButtonText, { color: course.color }]}>
                Practice Coding
              </Text>
            </TouchableOpacity>
          </View>
        )}

        {course.locked && (
          <View style={styles.lockedOverlay}>
            <Text style={styles.lockedText}>Complete prerequisite courses to unlock</Text>
          </View>
        )}
      </LinearGradient>
    </TouchableOpacity>
  );

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>💻 Learn to Code</Text>
        <Text style={styles.subtitle}>Master programming with AI-powered personalized coding education 🤖</Text>
      </View>

      {/* Search */}
      <View style={styles.searchContainer}>
        <View style={styles.searchInputContainer}>
          <Search size={20} color="#64748b" />
          <TextInput
            style={styles.searchInput}
            placeholder="Search courses..."
            value={searchQuery}
            onChangeText={setSearchQuery}
            placeholderTextColor="#94a3b8"
            onSubmitEditing={() => { /* trigger filter; state already updates */ }}
            returnKeyType="search"
          />
        </View>
        <TouchableOpacity style={styles.filterButton}>
          <Filter size={20} color="#64748b" />
        </TouchableOpacity>
      </View>

      {/* Categories */}
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        style={styles.categoriesContainer}
        contentContainerStyle={styles.categoriesContent}
      >
        {categories.map(renderCategoryChip)}
      </ScrollView>

      {/* Courses */}
      <View style={styles.coursesContainer}>
        <Text style={styles.coursesTitle}>
          {selectedCategory === 'all' ? 'All Courses' : categories.find(c => c.id === selectedCategory)?.name}
          ({filteredCourses.length})
        </Text>
        {filteredCourses.map(renderCourseCard)}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    paddingTop: 60,
    paddingHorizontal: 20,
    paddingBottom: 24,
  },
  title: {
    fontSize: 28,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 16,
    color: '#64748b',
  },
  searchContainer: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    marginBottom: 20,
    gap: 12,
  },
  searchInputContainer: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#ffffff',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
    gap: 12,
  },
  searchInput: {
    flex: 1,
    fontSize: 16,
    color: '#1e293b',
  },
  filterButton: {
    backgroundColor: '#ffffff',
    padding: 12,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  categoriesContainer: {
    marginBottom: 24,
  },
  categoriesContent: {
    paddingHorizontal: 20,
    gap: 12,
  },
  categoryChip: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#ffffff',
    borderRadius: 20,
    gap: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  categoryChipText: {
    fontSize: 14,
    color: '#64748b',
  },
  coursesContainer: {
    paddingHorizontal: 20,
  },
  coursesTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 16,
  },
  courseCard: {
    marginBottom: 16,
  },
  courseCardLocked: {
    opacity: 0.7,
  },
  courseCardGradient: {
    padding: 20,
    borderRadius: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  courseCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  courseCardIcon: {
    width: 40,
    height: 40,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  difficultyBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
  },
  difficultyText: {
    fontSize: 12,
    fontWeight: '600',
  },
  courseCardTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 8,
  },
  courseCardTitleLocked: {
    color: '#94a3b8',
  },
  courseCardDescription: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 20,
    marginBottom: 12,
  },
  courseCardDescriptionLocked: {
    color: '#94a3b8',
  },
  courseCardMeta: {
    marginBottom: 16,
  },
  courseCardMetaText: {
    fontSize: 13,
    color: '#94a3b8',
  },
  courseCardMetaTextLocked: {
    color: '#cbd5e1',
  },
  courseCardProgress: {
    marginBottom: 16,
  },
  progressBarContainer: {
    height: 6,
    backgroundColor: '#e2e8f0',
    borderRadius: 3,
    marginBottom: 8,
  },
  progressBar: {
    height: '100%',
    borderRadius: 3,
  },
  progressText: {
    fontSize: 12,
    color: '#64748b',
  },
  startButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    gap: 8,
  },
  startButtonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#ffffff',
  },
  courseButtons: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  practiceButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    borderWidth: 1.5,
    gap: 8,
    minWidth: '45%',
  },
  practiceButtonText: {
    fontSize: 14,
    fontWeight: '600',
  },
  lessonsButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    borderWidth: 1.5,
    gap: 8,
    minWidth: '45%',
  },
  lessonsButtonText: {
    fontSize: 14,
    fontWeight: '600',
  },
  lockedOverlay: {
    alignItems: 'center',
    paddingVertical: 12,
  },
  lockedText: {
    fontSize: 14,
    color: '#94a3b8',
    textAlign: 'center',
  },
});