import React, { useState, useRef, useEffect, useMemo } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TextInput,
  TouchableOpacity,
  KeyboardAvoidingView,
  Platform,
  Dimensions,
  Alert,
} from 'react-native';
import * as Clipboard from 'expo-clipboard';
import {
  Send,
  Bot,
  User,
  Lightbulb,
  BookOpen,
  Code,
  GraduationCap,
  Terminal,
  Bug,
  Copy,
  Star,
  ThumbsUp,
  RefreshCw,
  Award,
  Target,
  Search as SearchIcon,
  Menu,
  X,
  ChevronRight,
  Clock,
  Play,
} from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { useResponsive } from '../../hooks/useResponsive';
import { useAuth } from '../../hooks/useAuth';
import { getAuthToken } from '../../app/utils/auth';
import { setAuthToken } from '../utils/auth';
import { BASE_URL } from '../utils/api';
import {
  tutoringTopics,
  getTopicsByDifficulty,
  type DifficultyLevel,
  type Subtopic,
  type TopicCategory
} from '../../utils/tutoringTopics';

const { width: screenWidth } = Dimensions.get('window');

interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  suggestions?: string[];
  codeBlocks?: string[];
  isLiked?: boolean;
  isBookmarked?: boolean;
  difficulty?: 'beginner' | 'intermediate' | 'advanced';
  topic?: string;
  preview?: string;
}

interface QuickAction {
  id: string;
  title: string;
  icon: React.ComponentType<any>;
  color: string;
  prompt: string;
}

export default function AITutor() {
  const { colors } = useTheme();
  const { isDesktop, isTablet, isMobile } = useResponsive();
  const { isAuthenticated } = useAuth();
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: "Hey! I'm CodeMate, your AI coding tutor specializing in Python and React. Ready to help you master full-stack development, build powerful backends with Python, create beautiful UIs with React, and debug your code. Choose a difficulty level and topic to get started!",
      isUser: false,
      timestamp: new Date(),
      suggestions: ['Beginner: Python Basics', 'Intermediate: React Hooks', 'Advanced: Full-Stack'],
      difficulty: 'beginner',
      topic: 'introduction',
      preview: 'Welcome! Select a difficulty level and topic to begin learning!',
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [token, setToken] = useState('');
  const [selectedTab, setSelectedTab] = useState('all');
  const [showSidebar, setShowSidebar] = useState(!isMobile);
  const [searchQuery, setSearchQuery] = useState('');
  const [inputHeight, setInputHeight] = useState(40);
  const [learningProgress, setLearningProgress] = useState({ python: 0, react: 0, fullstack: 0 });
  const [selectedDifficulty, setSelectedDifficulty] = useState<DifficultyLevel | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedSubtopic, setSelectedSubtopic] = useState<Subtopic | null>(null);
  const [showTopics, setShowTopics] = useState(true);
  const scrollViewRef = useRef<ScrollView>(null);
  const tabsScrollRef = useRef<ScrollView>(null);

  // Get token from auth storage
  useEffect(() => {
    const loadToken = async () => {
      const authToken = getAuthToken();
      if (authToken) {
        setToken(authToken);
      }
    };
    loadToken();
  }, [isAuthenticated]);

  const detectLanguage = (text: string): string => {
    if (text.includes('def ') || text.includes('print(')) return 'python';
    if (text.includes('import React') || text.includes('useState')) return 'tsx';
    return 'unknown';
  };

  const formatMessageText = (text: string) => {
    const codeRegex = /```[\s\S]*?```/g;
    const codeBlocks = text.match(codeRegex) || [];
    const parts = text.split(codeRegex);
    const elements: React.ReactNode[] = [];
    let codeIdx = 0;

    parts.forEach((part, i) => {
      elements.push(
        <Text key={`part-${i}`} style={styles.messageText}>
          {part}
        </Text>
      );
      if (codeBlocks[codeIdx]) {
        elements.push(
          <View key={`code-${codeIdx}`} style={styles.codeBlockContainer}>
            <View style={styles.codeBlockHeader}>
              <Text style={styles.codeBlockTitle}>{detectLanguage(codeBlocks[codeIdx])}</Text>
              <TouchableOpacity onPress={() => copyToClipboard(codeBlocks[codeIdx])}>
                <Copy size={14} color={colors.primary} />
              </TouchableOpacity>
            </View>
            <View style={styles.codeBlock}>
              <Text style={styles.codeText}>{codeBlocks[codeIdx].replace(/```/g, '').trim()}</Text>
            </View>
          </View>
        );
        codeIdx++;
      }
    });

    return { elements, codeBlocks };
  };

  const copyToClipboard = async (text: string) => {
    await Clipboard.setStringAsync(text);
    Alert.alert('Copied!', 'Code copied to clipboard');
  };

  const toggleLike = (messageId: string) => {
    setMessages((prev) => prev.map((msg) => (msg.id === messageId ? { ...msg, isLiked: !msg.isLiked } : msg)));
  };

  const toggleBookmark = (messageId: string) => {
    setMessages((prev) => prev.map((msg) => (msg.id === messageId ? { ...msg, isBookmarked: !msg.isBookmarked } : msg)));
  };

  const updateLearningProgress = (topic: string) => {
    const key = topic.toLowerCase() as keyof typeof learningProgress;
    if (learningProgress[key] !== undefined) {
      setLearningProgress((prev) => ({ ...prev, [key]: Math.min(prev[key] + 5, 100) }));
    }
  };


  const tutorTabs = [
    { id: 'all', title: 'All Topics', icon: BookOpen, color: '#3b82f6' },
    { id: 'python', title: 'Python', icon: Code, color: '#3776ab' },
    { id: 'react', title: 'React', icon: Lightbulb, color: '#61dafb' },
    { id: 'debug', title: 'Debug', icon: Bug, color: '#ff6b6b' },
    { id: 'fullstack', title: 'Full-Stack', icon: Terminal, color: '#4ecdc4' },
    { id: 'practice', title: 'Practice', icon: Target, color: '#ffd93d' },
    { id: 'advanced', title: 'Advanced', icon: Award, color: '#96ceb4' },
  ];

  const quickActions: QuickAction[] = [
    { id: '1', title: 'Python Basics', icon: Code, color: '#3776ab', prompt: 'Teach me Python fundamentals for backend development' },
    { id: '2', title: 'React Hooks', icon: Lightbulb, color: '#61dafb', prompt: 'Explain React hooks and modern React patterns' },
    { id: '3', title: 'Debug Help', icon: Bug, color: '#ff6b6b', prompt: 'Help me debug my Python/React code' },
    { id: '4', title: 'Full-Stack', icon: Terminal, color: '#4ecdc4', prompt: 'How do Python and React work together in full-stack apps?' },
    { id: '5', title: 'Practice', icon: Target, color: '#ffd93d', prompt: 'Give me a coding challenge to practice' },
    { id: '6', title: 'Best Practices', icon: Award, color: '#96ceb4', prompt: 'Teach me coding best practices and clean code' },
  ];

  const filteredMessages = useMemo(() => {
    return messages.filter((msg) => {
      const matchesTab = selectedTab === 'all' || msg.topic === selectedTab;
      const matchesSearch = msg.text.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesTab && matchesSearch;
    });
  }, [messages, selectedTab, searchQuery]);

  const scrollToBottom = () => {
    scrollViewRef.current?.scrollToEnd({ animated: true });
  };

  useEffect(() => {
    scrollToBottom();
  }, [filteredMessages]);

  const sendMessage = async (text: string, difficulty?: DifficultyLevel, topic?: string, context?: any) => {
    if (!text.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: text.trim(),
      isUser: true,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setInputHeight(40);
    setIsTyping(true);
    setShowTopics(false); // Hide topics view when chatting

    const difficultyLevel = difficulty || selectedDifficulty || 'beginner';
    const subject = topic || selectedSubtopic?.id || 'coding';

    try {
      const res = await fetch(`${BASE_URL}/api/v1/tutor/ai/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          message: text,
          subject: subject,
          difficulty_level: difficultyLevel,
          context: context || {
            topic: selectedSubtopic?.title || topic,
            category: selectedCategory,
            difficulty: difficultyLevel,
          },
        }),
      });

      if (res.ok) {
        const data = await res.json();
        const aiResponse: Message = {
          id: (Date.now() + 1).toString(),
          text: data?.response || 'No response',
          isUser: false,
          timestamp: new Date(),
          suggestions: ['Show me code', 'Give me an example', 'Give me a challenge'],
          preview: `AI Tutor: ${data?.response?.substring(0, 80)}...`,
        };
        setMessages((prev) => [...prev, aiResponse]);
        try {
          const userId = token ? 'me' : 'anonymous';
          await fetch(`${BASE_URL}/api/v1/analytics/track-session?user_id=${encodeURIComponent(userId)}`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              ...(token ? { Authorization: `Bearer ${token}` } : {}),
            },
            body: JSON.stringify({
              course_id: 'codemate-tutor',
              lesson_id: selectedSubtopic?.id || 'chat',
              duration_minutes: 1,
              watched_percentage: 0,
              difficulty_level: difficultyLevel,
            }),
          });
        } catch { }
        setIsTyping(false);
        return;
      } else {
        // Handle API error response
        let errorMessage = 'Unable to get AI response. Please try again.';
        try {
          const errorData = await res.json();
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (parseError) {
          errorMessage = `API Error: ${res.status} ${res.statusText}`;
        }
        console.error('Tutor API error:', errorMessage, 'Status:', res.status);

        // Show error message to user instead of simulated response
        const errorResponse: Message = {
          id: (Date.now() + 1).toString(),
          text: `Sorry, I'm having trouble connecting to the AI tutor right now. Error: ${errorMessage}. Please try again in a moment.`,
          isUser: false,
          timestamp: new Date(),
          suggestions: ['Try again', 'Check connection', 'Contact support'],
          preview: `Error: ${errorMessage.substring(0, 80)}...`,
        };
        setMessages((prev) => [...prev, errorResponse]);
        setIsTyping(false);
        return;
      }
    } catch (e: any) {
      // Handle network or other errors
      console.error('Tutor API request failed:', e);
      const errorMessage = e?.message || 'Network error. Please check your connection.';

      // Show error message to user instead of simulated response
      const errorResponse: Message = {
        id: (Date.now() + 1).toString(),
        text: `Sorry, I couldn't connect to the AI tutor. ${errorMessage}. Please check your internet connection and try again.`,
        isUser: false,
        timestamp: new Date(),
        suggestions: ['Try again', 'Check connection'],
        preview: `Connection Error: ${errorMessage.substring(0, 80)}...`,
      };
      setMessages((prev) => [...prev, errorResponse]);
      setIsTyping(false);
      return;
    }
  };

  const regenerateLast = () => {
    const lastUserMsg = messages.filter((m) => m.isUser).pop();
    if (lastUserMsg) sendMessage(lastUserMsg.text);
  };

  const handleQuickAction = (action: QuickAction) => {
    sendMessage(action.prompt);
  };

  const handleSuggestion = (suggestion: string) => {
    sendMessage(suggestion);
  };

  const handleDifficultySelect = (difficulty: DifficultyLevel) => {
    setSelectedDifficulty(difficulty);
    setSelectedCategory(null);
    setSelectedSubtopic(null);
    setShowTopics(true);
  };

  const handleCategorySelect = (categoryId: string) => {
    setSelectedCategory(categoryId);
    setSelectedSubtopic(null);
  };

  const handleSubtopicSelect = (subtopic: Subtopic) => {
    setSelectedSubtopic(subtopic);
    // Start tutoring session with this subtopic
    sendMessage(
      subtopic.prompt,
      selectedDifficulty || 'beginner',
      subtopic.id,
      {
        topic: subtopic.title,
        category: selectedCategory,
        difficulty: selectedDifficulty || 'beginner',
        description: subtopic.description,
      }
    );
  };

  const resetTopicSelection = () => {
    setSelectedDifficulty(null);
    setSelectedCategory(null);
    setSelectedSubtopic(null);
    setShowTopics(true);
  };

  const renderMessage = (message: Message) => {
    const { elements } = formatMessageText(message.text);
    return (
      <View key={message.id} style={[styles.messageContainer, message.isUser && styles.userMessageContainer]}>
        <View style={[styles.messageAvatar, message.isUser ? styles.userAvatar : styles.botAvatar]}>
          {message.isUser ? <User size={16} color="#fff" /> : <Bot size={16} color="#fff" />}
        </View>
        <View style={[styles.messageContent, message.isUser ? styles.userMessage : styles.botMessage]}>
          {!message.isUser && message.difficulty && (
            <View style={styles.badgeContainer}>
              <View
                style={[
                  styles.difficultyBadge,
                  message.difficulty === 'beginner' && styles.beginnerBadge,
                  message.difficulty === 'intermediate' && styles.intermediateBadge,
                  message.difficulty === 'advanced' && styles.advancedBadge,
                ]}
              >
                <Text style={styles.badgeText}>{message.difficulty.toUpperCase()}</Text>
              </View>
              {message.topic && (
                <View style={styles.topicBadge}>
                  <Text style={styles.badgeText}>{message.topic}</Text>
                </View>
              )}
            </View>
          )}

          {!message.isUser && message.preview && (
            <View style={styles.previewHeader}>
              <Text style={styles.previewText}>{message.preview}</Text>
            </View>
          )}

          <View style={styles.messageTextContainer}>{elements}</View>

          {!message.isUser && (
            <View style={styles.messageActions}>
              <TouchableOpacity
                style={styles.actionButton}
                onPress={() => {
                  toggleLike(message.id);
                  if (message.topic) updateLearningProgress(message.topic);
                }}
              >
                <ThumbsUp size={16} color={message.isLiked ? colors.primary : '#71767b'} />
                <Text style={[styles.actionText, message.isLiked && styles.actionTextActive]}>
                  {message.isLiked ? 'Learned!' : 'Learn'}
                </Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.actionButton} onPress={() => toggleBookmark(message.id)}>
                <Star size={16} color={message.isBookmarked ? '#ffd700' : '#71767b'} />
                <Text style={[styles.actionText, message.isBookmarked && styles.actionTextActive]}>
                  {message.isBookmarked ? 'Saved' : 'Save'}
                </Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.actionButton} onPress={regenerateLast}>
                <RefreshCw size={16} color="#71767b" />
                <Text style={styles.actionText}>Regenerate</Text>
              </TouchableOpacity>
            </View>
          )}

          {message.suggestions && (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.suggestionsContainer}>
              {message.suggestions.map((s, i) => (
                <TouchableOpacity key={i} style={styles.suggestionChip} onPress={() => handleSuggestion(s)}>
                  <Text style={styles.suggestionText}>{s}</Text>
                </TouchableOpacity>
              ))}
            </ScrollView>
          )}
        </View>
      </View>
    );
  };

  const styles = createStyles(colors, isDesktop, isTablet, isMobile);

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <View style={[styles.sidebar, !showSidebar && styles.sidebarHidden]}>
        <TouchableOpacity style={styles.sidebarToggle} onPress={() => setShowSidebar(!showSidebar)}>
          {showSidebar ? <X size={20} color="#fff" /> : <Menu size={20} color="#fff" />}
        </TouchableOpacity>
        {showSidebar && (
          <View style={styles.sidebarContent}>
            <View style={styles.searchContainer}>
              <SearchIcon size={16} color="#71767b" />
              <TextInput style={styles.searchInput} placeholder="Search lessons..." value={searchQuery} onChangeText={setSearchQuery} />
            </View>
            <ScrollView horizontal ref={tabsScrollRef} style={styles.tabsScrollView} showsHorizontalScrollIndicator={false}>
              {tutorTabs.map((tab) => {
                const Icon = tab.icon;
                const isSelected = selectedTab === tab.id;
                return (
                  <TouchableOpacity key={tab.id} style={[styles.tabButton, isSelected && { backgroundColor: tab.color + '10' }]} onPress={() => setSelectedTab(tab.id)}>
                    <Icon size={18} color={isSelected ? tab.color : '#71767b'} />
                    <Text style={[styles.tabText, isSelected && { color: tab.color }]}>{tab.title}</Text>
                  </TouchableOpacity>
                );
              })}
            </ScrollView>
            <View style={styles.quickActionsList}>
              {quickActions.map((action) => (
                <TouchableOpacity key={action.id} style={[styles.quickActionButton, { borderColor: action.color }]} onPress={() => handleQuickAction(action)}>
                  <action.icon size={18} color={action.color} />
                  <Text style={styles.quickActionText}>{action.title}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <View style={styles.progressContainer}>
              <Text style={styles.progressTitle}>Learning Progress</Text>
              {Object.entries(learningProgress).map(([key, value]) => (
                <View key={key} style={styles.progressItem}>
                  <Text style={styles.progressLabel}>{key.charAt(0).toUpperCase() + key.slice(1)}</Text>
                  <View style={styles.progressBar}>
                    <View style={[styles.progressFill, { width: `${value}%` }]} />
                  </View>
                  <Text style={styles.progressText}>{value}%</Text>
                </View>
              ))}
            </View>
          </View>
        )}
      </View>

      <View style={styles.mainContainer}>
        <View style={styles.header}>
          <View style={styles.headerContent}>
            <View style={styles.headerLeft}>
              <GraduationCap size={24} color="#fff" />
              <View>
                <Text style={styles.title}>CodeMate</Text>
                <Text style={styles.subtitle}>AI Coding Tutor</Text>
              </View>
            </View>
            <View style={styles.headerRight}>
              {!showTopics && messages.length > 1 && (
                <TouchableOpacity style={styles.backToTopicsButton} onPress={resetTopicSelection}>
                  <Text style={styles.backToTopicsText}>← Back to Topics</Text>
                </TouchableOpacity>
              )}
              <Text style={styles.statusText}>Edumate AI Tutor</Text>
            </View>
          </View>
        </View>

        {showTopics && !selectedDifficulty && (
          <ScrollView style={styles.topicsContainer} contentContainerStyle={styles.topicsContent}>
            <Text style={styles.topicsTitle}>Choose Your Learning Level</Text>
            <Text style={styles.topicsSubtitle}>Select a difficulty level to see available topics</Text>
            <View style={styles.difficultyGrid}>
              {tutoringTopics.map((level) => (
                <TouchableOpacity
                  key={level.level}
                  style={[styles.difficultyCard, { borderColor: level.color }]}
                  onPress={() => handleDifficultySelect(level.level)}
                >
                  <Text style={styles.difficultyIcon}>{level.icon}</Text>
                  <Text style={[styles.difficultyTitle, { color: level.color }]}>{level.title}</Text>
                  <Text style={styles.difficultyDescription}>{level.description}</Text>
                  <View style={styles.difficultyStats}>
                    <Text style={styles.difficultyStatsText}>
                      {level.categories.reduce((acc, cat) => acc + cat.subtopics.length, 0)} Topics
                    </Text>
                  </View>
                </TouchableOpacity>
              ))}
            </View>
          </ScrollView>
        )}

        {showTopics && selectedDifficulty && !selectedCategory && (
          <ScrollView style={styles.topicsContainer} contentContainerStyle={styles.topicsContent}>
            <View style={styles.topicsHeader}>
              <TouchableOpacity onPress={() => setSelectedDifficulty(null)}>
                <Text style={styles.backButtonText}>← Back</Text>
              </TouchableOpacity>
              <Text style={styles.topicsTitle}>
                {getTopicsByDifficulty(selectedDifficulty)?.title} Topics
              </Text>
            </View>
            {getTopicsByDifficulty(selectedDifficulty)?.categories.map((category) => (
              <TouchableOpacity
                key={category.id}
                style={[styles.categoryCard, { borderColor: category.color }]}
                onPress={() => handleCategorySelect(category.id)}
              >
                <View style={styles.categoryHeader}>
                  <Text style={styles.categoryIcon}>{category.icon}</Text>
                  <View style={styles.categoryInfo}>
                    <Text style={[styles.categoryTitle, { color: category.color }]}>
                      {category.title}
                    </Text>
                    <Text style={styles.categoryDescription}>{category.description}</Text>
                  </View>
                  <ChevronRight size={20} color={category.color} />
                </View>
                <View style={styles.categoryFooter}>
                  <Text style={styles.categorySubtopicsCount}>
                    {category.subtopics.length} lessons
                  </Text>
                </View>
              </TouchableOpacity>
            ))}
          </ScrollView>
        )}

        {showTopics && selectedDifficulty && selectedCategory && (
          <ScrollView style={styles.topicsContainer} contentContainerStyle={styles.topicsContent}>
            <View style={styles.topicsHeader}>
              <TouchableOpacity onPress={() => setSelectedCategory(null)}>
                <Text style={styles.backButtonText}>← Back</Text>
              </TouchableOpacity>
              <Text style={styles.topicsTitle}>
                {getTopicsByDifficulty(selectedDifficulty)?.categories.find(c => c.id === selectedCategory)?.title}
              </Text>
            </View>
            {getTopicsByDifficulty(selectedDifficulty)?.categories
              .find(c => c.id === selectedCategory)
              ?.subtopics.map((subtopic) => (
                <TouchableOpacity
                  key={subtopic.id}
                  style={styles.subtopicCard}
                  onPress={() => handleSubtopicSelect(subtopic)}
                >
                  <View style={styles.subtopicHeader}>
                    <Text style={styles.subtopicIcon}>{subtopic.icon}</Text>
                    <View style={styles.subtopicInfo}>
                      <Text style={styles.subtopicTitle}>{subtopic.title}</Text>
                      <Text style={styles.subtopicDescription}>{subtopic.description}</Text>
                    </View>
                    <Play size={20} color={colors.primary} />
                  </View>
                  <View style={styles.subtopicFooter}>
                    <View style={styles.subtopicTime}>
                      <Clock size={14} color="#71767b" />
                      <Text style={styles.subtopicTimeText}>{subtopic.estimatedTime}</Text>
                    </View>
                    <TouchableOpacity
                      style={styles.startLearningButton}
                      onPress={() => handleSubtopicSelect(subtopic)}
                    >
                      <Text style={styles.startLearningText}>Start Learning</Text>
                    </TouchableOpacity>
                  </View>
                </TouchableOpacity>
              ))}
          </ScrollView>
        )}

        {!showTopics && (
          <ScrollView ref={scrollViewRef} style={styles.messagesContainer} contentContainerStyle={styles.messagesContent} showsVerticalScrollIndicator={false}>
            {filteredMessages.map(renderMessage)}
            {isTyping && (
              <View style={styles.typingIndicator}>
                <View style={styles.messageAvatar}>
                  <Bot size={16} color="#fff" />
                </View>
                <View style={styles.typingContent}>
                  <Text style={styles.typingText}>AI Tutor is thinking...</Text>
                  <View style={styles.typingDots}>
                    <View style={styles.typingDot} />
                    <View style={styles.typingDot} />
                    <View style={styles.typingDot} />
                  </View>
                </View>
              </View>
            )}
          </ScrollView>
        )}

        {!showTopics && (
          <View style={styles.inputContainer}>
            <View style={[styles.inputWrapper, { height: inputHeight }]}>
              <TextInput
                style={styles.textInput}
                placeholder="Ask about Python, React, or full-stack..."
                value={inputText}
                onChangeText={setInputText}
                multiline
                maxLength={500}
                onContentSizeChange={(e) => setInputHeight(Math.min(100, Math.max(40, e.nativeEvent.contentSize.height)))}
                onSubmitEditing={() => sendMessage(inputText)}
              />
              <TouchableOpacity style={[styles.sendButton, !inputText.trim() && styles.sendButtonDisabled]} onPress={() => sendMessage(inputText)} disabled={!inputText.trim()}>
                <Send size={20} color={!inputText.trim() ? '#71767b' : '#fff'} />
              </TouchableOpacity>
            </View>
            {inputText && (
              <View style={styles.inputPreview}>
                <Text style={styles.inputPreviewText}>Preview: Tutor will respond to "{inputText.substring(0, 50)}..."</Text>
              </View>
            )}
          </View>
        )}
      </View>
    </KeyboardAvoidingView>
  );
}

const createStyles = (colors: any, isDesktop: boolean, isTablet: boolean, isMobile: boolean) =>
  StyleSheet.create({
    container: { flex: 1, backgroundColor: '#000', flexDirection: 'row' },
    sidebar: { width: 280, backgroundColor: '#000', padding: 20, borderRightWidth: 1, borderRightColor: '#1a1a1a' },
    sidebarHidden: { width: 0 },
    sidebarToggle: { alignSelf: 'flex-end', padding: 10 },
    sidebarContent: { flex: 1 },
    searchContainer: { flexDirection: 'row', backgroundColor: '#1a1a1a', borderRadius: 20, paddingHorizontal: 12, marginBottom: 20, alignItems: 'center' },
    searchInput: { flex: 1, color: '#fff', paddingVertical: 8 },
    tabsScrollView: { marginBottom: 20 },
    tabButton: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 16, paddingVertical: 10, borderRadius: 20, borderWidth: 1, borderColor: '#1a1a1a', marginRight: 8, gap: 8 },
    tabText: { fontSize: 14, fontWeight: '600', color: '#71767b' },
    quickActionsList: { gap: 8, marginBottom: 20 },
    quickActionButton: { flexDirection: 'row', alignItems: 'center', padding: 12, borderRadius: 12, borderWidth: 1, gap: 8 },
    quickActionText: { fontSize: 14, color: '#fff', fontWeight: '500' },
    progressContainer: { marginTop: 20 },
    progressTitle: { fontSize: 16, fontWeight: '700', color: '#fff', marginBottom: 12 },
    progressItem: { flexDirection: 'row', alignItems: 'center', gap: 12, marginBottom: 8 },
    progressLabel: { fontSize: 14, fontWeight: '600', color: '#fff', width: 70 },
    progressBar: { flex: 1, height: 8, backgroundColor: '#1a1a1a', borderRadius: 4 },
    progressFill: { height: '100%', backgroundColor: '#1d9bf0', borderRadius: 3 },
    progressText: { fontSize: 14, color: '#1d9bf0', width: 40, textAlign: 'right' },
    mainContainer: { flex: 1, maxWidth: isDesktop ? 800 : '100%', marginHorizontal: 'auto' as any },
    header: { padding: 20, borderBottomWidth: 1, borderBottomColor: '#1a1a1a' },
    headerContent: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
    headerLeft: { flexDirection: 'row', alignItems: 'center', gap: 12 },
    headerRight: { flexDirection: 'row', alignItems: 'center', gap: 12 },
    title: { fontSize: 24, fontWeight: '700', color: '#fff' },
    subtitle: { fontSize: 14, color: '#71767b' },
    statusText: { color: '#00ff88', fontWeight: '500' },
    backToTopicsButton: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 8, backgroundColor: '#1a1a1a', marginRight: 8 },
    backToTopicsText: { color: '#1d9bf0', fontSize: 14, fontWeight: '600' },
    topicsContainer: { flex: 1, backgroundColor: '#000' },
    topicsContent: { padding: 20, paddingBottom: 100 },
    topicsTitle: { fontSize: 28, fontWeight: '700', color: '#fff', marginBottom: 8 },
    topicsSubtitle: { fontSize: 16, color: '#71767b', marginBottom: 24 },
    topicsHeader: { flexDirection: 'row', alignItems: 'center', marginBottom: 20, gap: 12 },
    backButtonText: { color: '#1d9bf0', fontSize: 16, fontWeight: '600' },
    difficultyGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 16, marginTop: 20 },
    difficultyCard: { width: isMobile ? '100%' : isTablet ? '48%' : '31%', backgroundColor: '#0d1117', borderRadius: 16, padding: 24, borderWidth: 2, alignItems: 'center' },
    difficultyIcon: { fontSize: 48, marginBottom: 12 },
    difficultyTitle: { fontSize: 24, fontWeight: '700', marginBottom: 8 },
    difficultyDescription: { fontSize: 14, color: '#71767b', textAlign: 'center', marginBottom: 16 },
    difficultyStats: { marginTop: 12, paddingTop: 12, borderTopWidth: 1, borderTopColor: '#1a1a1a', width: '100%' },
    difficultyStatsText: { fontSize: 14, color: '#fff', textAlign: 'center', fontWeight: '600' },
    categoryCard: { backgroundColor: '#0d1117', borderRadius: 12, padding: 16, marginBottom: 12, borderWidth: 1 },
    categoryHeader: { flexDirection: 'row', alignItems: 'center', marginBottom: 12 },
    categoryIcon: { fontSize: 32, marginRight: 12 },
    categoryInfo: { flex: 1 },
    categoryTitle: { fontSize: 18, fontWeight: '700', marginBottom: 4 },
    categoryDescription: { fontSize: 14, color: '#71767b' },
    categoryFooter: { flexDirection: 'row', justifyContent: 'flex-end' },
    categorySubtopicsCount: { fontSize: 12, color: '#71767b', fontWeight: '600' },
    subtopicCard: { backgroundColor: '#0d1117', borderRadius: 12, padding: 16, marginBottom: 12, borderWidth: 1, borderColor: '#1a1a1a' },
    subtopicHeader: { flexDirection: 'row', alignItems: 'flex-start', marginBottom: 12 },
    subtopicIcon: { fontSize: 24, marginRight: 12 },
    subtopicInfo: { flex: 1 },
    subtopicTitle: { fontSize: 16, fontWeight: '700', color: '#fff', marginBottom: 4 },
    subtopicDescription: { fontSize: 14, color: '#71767b' },
    subtopicFooter: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 12, paddingTop: 12, borderTopWidth: 1, borderTopColor: '#1a1a1a' },
    subtopicTime: { flexDirection: 'row', alignItems: 'center', gap: 6 },
    subtopicTimeText: { fontSize: 12, color: '#71767b' },
    startLearningButton: { backgroundColor: '#1d9bf0', paddingHorizontal: 16, paddingVertical: 8, borderRadius: 8 },
    startLearningText: { color: '#fff', fontSize: 14, fontWeight: '600' },
    messagesContainer: { flex: 1, padding: 20 },
    messagesContent: { paddingBottom: 100 },
    messageContainer: { flexDirection: 'row', marginBottom: 16, alignItems: 'flex-start' },
    userMessageContainer: { flexDirection: 'row-reverse' },
    messageAvatar: { width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(29, 155, 240, 0.2)', borderWidth: 1, borderColor: '#1d9bf0', marginHorizontal: 8 },
    userAvatar: { backgroundColor: 'rgba(0, 255, 136, 0.2)', borderColor: '#00ff88' },
    botAvatar: { backgroundColor: 'rgba(29, 155, 240, 0.2)', borderColor: '#1d9bf0' },
    messageContent: { maxWidth: '75%' },
    botMessage: { backgroundColor: '#0d1117', padding: 12, borderRadius: 12, borderWidth: 1, borderColor: '#30363d', marginLeft: 4 },
    userMessage: { backgroundColor: '#1d9bf0', padding: 12, borderRadius: 12, marginRight: 4 },
    badgeContainer: { flexDirection: 'row', gap: 8, marginBottom: 8 },
    difficultyBadge: { paddingHorizontal: 8, paddingVertical: 4, borderRadius: 12 },
    beginnerBadge: { backgroundColor: '#4ecdc4' },
    intermediateBadge: { backgroundColor: '#ffd93d' },
    advancedBadge: { backgroundColor: '#ff6b6b' },
    topicBadge: { backgroundColor: '#262626', paddingHorizontal: 8, paddingVertical: 4, borderRadius: 12 },
    badgeText: { fontSize: 10, fontWeight: '600', color: '#fff' },
    previewHeader: { backgroundColor: 'rgba(29,155,240,0.1)', padding: 8, borderRadius: 6, marginBottom: 8 },
    previewText: { fontSize: 12, color: '#1d9bf0', fontStyle: 'italic' },
    messageTextContainer: { marginBottom: 8 },
    messageText: { fontSize: 15, lineHeight: 22, color: '#fff' },
    codeBlockContainer: { marginVertical: 8, backgroundColor: '#161b22', borderRadius: 6, borderWidth: 1, borderColor: '#30363d' },
    codeBlockHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', backgroundColor: '#21262d', padding: 8 },
    codeBlockTitle: { fontSize: 12, fontWeight: '600', color: '#58a6ff' },
    codeBlock: { padding: 12 },
    codeText: { fontSize: 13, fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace', color: '#c9d1d9', lineHeight: 18 },
    messageActions: { flexDirection: 'row', marginTop: 8, gap: 12 },
    actionButton: { flexDirection: 'row', alignItems: 'center', gap: 4, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.05)' },
    actionText: { fontSize: 12, color: '#71767b' },
    actionTextActive: { color: colors.primary },
    suggestionsContainer: { marginTop: 8 },
    suggestionChip: { backgroundColor: 'rgba(29,155,240,0.1)', paddingHorizontal: 12, paddingVertical: 6, borderRadius: 12, marginRight: 8, borderWidth: 1, borderColor: 'rgba(29,155,240,0.2)' },
    suggestionText: { fontSize: 13, color: '#1d9bf0' },
    typingIndicator: { flexDirection: 'row', alignItems: 'flex-start', marginBottom: 16 },
    typingContent: { backgroundColor: '#0d1117', padding: 12, borderRadius: 12, marginLeft: 8, borderWidth: 1, borderColor: '#30363d', flex: 1 },
    typingText: { fontSize: 15, color: '#71767b', marginBottom: 8 },
    typingDots: { flexDirection: 'row', gap: 4 },
    typingDot: { width: 6, height: 6, borderRadius: 3, backgroundColor: '#71767b' },
    inputContainer: { padding: 20, backgroundColor: '#000', borderTopWidth: 1, borderTopColor: '#1a1a1a' },
    inputWrapper: { flexDirection: 'row', alignItems: 'flex-end', backgroundColor: '#0d1117', borderRadius: 20, paddingHorizontal: 16, paddingVertical: 12, borderWidth: 1, borderColor: '#30363d' },
    textInput: { flex: 1, fontSize: 15, color: '#fff' },
    sendButton: { width: 36, height: 36, borderRadius: 18, backgroundColor: '#1d9bf0', alignItems: 'center', justifyContent: 'center', marginLeft: 8 },
    sendButtonDisabled: { backgroundColor: 'rgba(255,255,255,0.1)' },
    inputPreview: { marginTop: 8, padding: 8, backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: 6 },
    inputPreviewText: { fontSize: 12, color: '#71767b', fontStyle: 'italic' },
  });