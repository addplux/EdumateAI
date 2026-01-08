/**
 * Lesson List Screen - Shows detailed lessons for a course
 */

import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { ArrowLeft, Play, Clock, CheckCircle, BookOpen, Code, Target } from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { router, useLocalSearchParams } from 'expo-router';
import { apiFetch } from '../utils/api';

interface Lesson {
  id: string;
  title: string;
  duration: string;
  type: 'video' | 'project' | 'quiz';
  video_id?: string;
  description: string;
}

interface Course {
  id: string;
  title: string;
  description: string;
  lessons: Lesson[];
}

export default function LessonList() {
  const { colors } = useTheme();
  const params = useLocalSearchParams();
  const courseId = params.courseId as string;
  const courseTitle = params.courseTitle as string;

  const [course, setCourse] = useState<Course | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadCourseLessons();
  }, [courseId]);

  const loadCourseLessons = async () => {
    try {
      setLoading(true);
      console.log(`Loading lessons for course ${courseId}...`);

      const lessons = await apiFetch<Lesson[]>(`/lessons/courses/${courseId}/lessons`);
      console.log('Lessons loaded:', lessons);

      setCourse({
        id: courseId,
        title: courseTitle || 'Course',
        description: '',
        lessons: lessons || []
      });
    } catch (err: any) {
      console.error('Error loading lessons:', err);
      console.log('Falling back to sample lessons...');

      // Fallback to sample lessons if API is not available
      const sampleLessons = getSampleLessons(courseId);
      setCourse({
        id: courseId,
        title: courseTitle || 'Course',
        description: '',
        lessons: sampleLessons
      });
    } finally {
      setLoading(false);
    }
  };

  const getSampleLessons = (courseId: string): Lesson[] => {
    if (courseId === '1') {
      // JavaScript Fundamentals sample lessons
      return [
        {
          id: 'js-1',
          title: 'Introduction to JavaScript',
          duration: '15 minutes',
          type: 'video',
          video_id: 'PkZNo7MFNFg',
          description: 'Learn what JavaScript is and how it works in web development'
        },
        {
          id: 'js-2',
          title: 'Variables and Data Types',
          duration: '20 minutes',
          type: 'video',
          video_id: 'PkZNo7MFNFg',
          description: 'Understanding variables, strings, numbers, and booleans'
        },
        {
          id: 'js-3',
          title: 'Functions and Scope',
          duration: '25 minutes',
          type: 'video',
          video_id: 'PkZNo7MFNFg',
          description: 'Creating and using functions, understanding scope'
        },
        {
          id: 'js-4',
          title: 'DOM Manipulation',
          duration: '30 minutes',
          type: 'video',
          video_id: 'PkZNo7MFNFg',
          description: 'Working with the Document Object Model'
        },
        {
          id: 'js-5',
          title: 'Event Handling',
          duration: '20 minutes',
          type: 'video',
          video_id: 'PkZNo7MFNFg',
          description: 'Handling user interactions and events'
        }
      ];
    } else if (courseId === '2') {
      // React Native Basics sample lessons
      return [
        {
          id: 'rn-1',
          title: 'Introduction to React Native',
          duration: '20 minutes',
          type: 'video',
          video_id: 'bMknfKXIFA8',
          description: 'What is React Native and how it works'
        },
        {
          id: 'rn-2',
          title: 'Setting Up Development Environment',
          duration: '25 minutes',
          type: 'video',
          video_id: 'bMknfKXIFA8',
          description: 'Installing React Native CLI and tools'
        },
        {
          id: 'rn-3',
          title: 'Your First React Native App',
          duration: '30 minutes',
          type: 'video',
          video_id: 'bMknfKXIFA8',
          description: 'Creating and running your first app'
        },
        {
          id: 'rn-4',
          title: 'Components and JSX',
          duration: '25 minutes',
          type: 'video',
          video_id: 'bMknfKXIFA8',
          description: 'Understanding React Native components'
        },
        {
          id: 'rn-5',
          title: 'Styling and Layout',
          duration: '30 minutes',
          type: 'video',
          video_id: 'bMknfKXIFA8',
          description: 'Styling components with StyleSheet'
        }
      ];
    }

    // Default sample lessons for other courses
    return [
      {
        id: 'default-1',
        title: 'Course Introduction',
        duration: '15 minutes',
        type: 'video',
        video_id: 'CBYHwZcbD-s',
        description: 'Introduction to the course content'
      },
      {
        id: 'default-2',
        title: 'Getting Started',
        duration: '20 minutes',
        type: 'video',
        video_id: 'CBYHwZcbD-s',
        description: 'Setting up your development environment'
      }
    ];
  };

  const handleLessonPress = (lesson: Lesson) => {
    if (lesson.type === 'video' && lesson.video_id) {
      router.push({
        pathname: '/(tabs)/video-player',
        params: {
          videoId: lesson.video_id,
          courseId: courseId,
          courseTitle: courseTitle,
          lessonTitle: lesson.title
        }
      });
    } else if (lesson.type === 'project') {
      // Navigate to CodeMate for project work
      router.push('/(tabs)/tutor');
    } else {
      Alert.alert('Coming Soon', 'This lesson type is not yet available');
    }
  };

  const getLessonIcon = (type: string) => {
    switch (type) {
      case 'video':
        return Play;
      case 'project':
        return Code;
      case 'quiz':
        return Target;
      default:
        return BookOpen;
    }
  };

  const getLessonColor = (type: string) => {
    switch (type) {
      case 'video':
        return '#3b82f6';
      case 'project':
        return '#10b981';
      case 'quiz':
        return '#f59e0b';
      default:
        return '#6b7280';
    }
  };

  const renderLesson = (lesson: Lesson, index: number) => {
    const Icon = getLessonIcon(lesson.type);
    const color = getLessonColor(lesson.type);

    return (
      <TouchableOpacity
        key={lesson.id}
        style={styles.lessonCard}
        onPress={() => handleLessonPress(lesson)}
      >
        <View style={styles.lessonHeader}>
          <View style={[styles.lessonIcon, { backgroundColor: color + '20' }]}>
            <Icon size={20} color={color} />
          </View>
          <View style={styles.lessonInfo}>
            <Text style={styles.lessonTitle}>{lesson.title}</Text>
            <Text style={styles.lessonDescription}>{lesson.description}</Text>
            <View style={styles.lessonMeta}>
              <View style={styles.lessonMetaItem}>
                <Clock size={14} color="#6b7280" />
                <Text style={styles.lessonMetaText}>{lesson.duration}</Text>
              </View>
              <View style={styles.lessonMetaItem}>
                <Text style={[styles.lessonType, { color }]}>{lesson.type}</Text>
              </View>
            </View>
          </View>
          <View style={styles.lessonNumber}>
            <Text style={styles.lessonNumberText}>{index + 1}</Text>
          </View>
        </View>
      </TouchableOpacity>
    );
  };

  if (loading) {
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => router.back()}>
            <ArrowLeft size={24} color={colors.text} />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Loading...</Text>
        </View>
        <View style={styles.loadingContainer}>
          <Text style={styles.loadingText}>Loading lessons...</Text>
        </View>
      </View>
    );
  }

  if (error || !course) {
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => router.back()}>
            <ArrowLeft size={24} color={colors.text} />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Error</Text>
        </View>
        <View style={styles.errorContainer}>
          <Text style={styles.errorText}>
            {error || 'Failed to load lessons'}
          </Text>
          <TouchableOpacity
            style={styles.retryButton}
            onPress={loadCourseLessons}
          >
            <Text style={styles.retryButtonText}>Retry</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()}>
          <ArrowLeft size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>{course.title}</Text>
      </View>

      {/* Course Info */}
      <LinearGradient
        colors={['#3b82f6', '#1d4ed8']}
        style={styles.courseHeader}
      >
        <Text style={styles.courseTitle}>{course.title}</Text>
        <Text style={styles.courseDescription}>
          {course.lessons.length} lessons • Complete course
        </Text>
      </LinearGradient>

      {/* Lessons List */}
      <ScrollView style={styles.lessonsContainer} showsVerticalScrollIndicator={false}>
        <Text style={styles.lessonsTitle}>Course Lessons</Text>
        {course.lessons.map((lesson, index) => renderLesson(lesson, index))}

        {/* Practice Section */}
        <View style={styles.practiceSection}>
          <Text style={styles.practiceTitle}>💡 Practice & Apply</Text>
          <Text style={styles.practiceDescription}>
            After completing the lessons, practice your skills with CodeMate
          </Text>
          <TouchableOpacity
            style={styles.practiceButton}
            onPress={() => router.push('/(tabs)/tutor')}
          >
            <Code size={20} color="#ffffff" />
            <Text style={styles.practiceButtonText}>Practice with CodeMate</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: '#ffffff',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1e293b',
    marginLeft: 16,
  },
  courseHeader: {
    padding: 24,
    margin: 16,
    borderRadius: 16,
  },
  courseTitle: {
    fontSize: 24,
    fontWeight: '700',
    color: '#ffffff',
    marginBottom: 8,
  },
  courseDescription: {
    fontSize: 16,
    color: '#e2e8f0',
  },
  lessonsContainer: {
    flex: 1,
    paddingHorizontal: 16,
  },
  lessonsTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 16,
  },
  lessonCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  lessonHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
  },
  lessonIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  lessonInfo: {
    flex: 1,
  },
  lessonTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 4,
  },
  lessonDescription: {
    fontSize: 14,
    color: '#64748b',
    marginBottom: 8,
  },
  lessonMeta: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  lessonMetaItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginRight: 16,
  },
  lessonMetaText: {
    fontSize: 12,
    color: '#6b7280',
    marginLeft: 4,
  },
  lessonType: {
    fontSize: 12,
    fontWeight: '600',
    textTransform: 'uppercase',
  },
  lessonNumber: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#f1f5f9',
    alignItems: 'center',
    justifyContent: 'center',
  },
  lessonNumberText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
  },
  practiceSection: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 20,
    marginTop: 20,
    marginBottom: 32,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  practiceTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 8,
  },
  practiceDescription: {
    fontSize: 14,
    color: '#64748b',
    marginBottom: 16,
    lineHeight: 20,
  },
  practiceButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#10b981',
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 8,
    gap: 8,
  },
  practiceButtonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#ffffff',
  },
  loadingContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  loadingText: {
    fontSize: 16,
    color: '#64748b',
  },
  errorContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 32,
  },
  errorText: {
    fontSize: 16,
    color: '#ef4444',
    textAlign: 'center',
    marginBottom: 16,
  },
  retryButton: {
    backgroundColor: '#3b82f6',
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderRadius: 8,
  },
  retryButtonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#ffffff',
  },
});
