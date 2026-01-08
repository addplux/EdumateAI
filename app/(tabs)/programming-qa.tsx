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
  Alert,
  Dimensions,
} from 'react-native';
// Clipboard imported dynamically to avoid type resolution issues in certain setups
import { LinearGradient } from 'expo-linear-gradient'; // Optional: Toggle for theme
import {
  Send,
  Bot,
  User,
  Code,
  Bug,
  BookOpen,
  Terminal,
  GitBranch,
  Lightbulb,
  CheckCircle,
  Copy,
  Star,
  ThumbsUp,
  RefreshCw,
  Filter,
  Search as SearchIcon,
  Menu,
  X,
} from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { useResponsive } from '../../hooks/useResponsive';
import { getAuthToken } from '../utils/auth'; // Fixed: Static import
import { BASE_URL } from '../utils/api';

const { width: screenWidth } = Dimensions.get('window');

interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  type?: 'question' | 'code_review' | 'concept' | 'suggestion';
  suggestions?: string[];
  codeBlocks?: string[];
  isLiked?: boolean;
  isBookmarked?: boolean;
  preview?: string; // New: For output previews
}

interface QuickAction {
  id: string;
  title: string;
  icon: React.ComponentType<any>;
  color: string;
  prompt: string;
  type: 'question' | 'code_review' | 'concept';
}

export default function ProgrammingQA() {
  const { colors } = useTheme(); // Assume colors: { background: '#000', text: '#fff', etc. }
  const { isDesktop, isTablet, isMobile } = useResponsive();
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: "Hello! I'm your AI Programming Assistant powered by Langflow. I can help you with:\n\n🔧 Code reviews and debugging\n📚 Programming concepts and explanations\n💡 Best practices and optimization\n🚀 Algorithm and data structure help\n\nWhat programming challenge can I help you solve today?",
      isUser: false,
      timestamp: new Date(),
      suggestions: ['Review my code', 'Explain a concept', 'Help with debugging', 'Algorithm help'],
      preview: 'Welcome to Programming Q&A – Ask about code, bugs, or concepts!',
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [token, setToken] = useState('');
  const [selectedTab, setSelectedTab] = useState('all');
  const [showSidebar, setShowSidebar] = useState(!isMobile); // New: Sidebar toggle
  const [searchQuery, setSearchQuery] = useState(''); // New: Message search
  const [inputHeight, setInputHeight] = useState(40); // New: Dynamic input resize
  const [showStars, setShowStars] = useState(false); // New: Toggle space theme
  const scrollViewRef = useRef<ScrollView>(null);
  const tabsScrollRef = useRef<ScrollView>(null);

  // Fixed: Get token on mount
  useEffect(() => {
    const t = getAuthToken();
    setToken(t ?? '');
  }, []);

  // Utility: Detect language
  const detectLanguage = (text: string): string => {
    if (text.includes('def ') || text.includes('print(')) return 'python';
    if (text.includes('import React')) return 'tsx';
    if (text.includes('function ') || text.includes('const ')) return 'javascript';
    return 'unknown';
  };

  // Fixed: Detect code blocks
  const detectCodeBlocks = (text: string): string[] => {
    const codeRegex = /```[\s\S]*?```/g;
    const matches = text.match(codeRegex);
    return matches ? matches.map((match) => match.replace(/```/g, '').trim()) : [];
  };

  // Fixed: Format message with safe indexing
  const formatMessageText = (text: string) => {
    const codeBlocks = detectCodeBlocks(text);
    const parts = text.split(/```[\s\S]*?```/);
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
              <Text style={styles.codeBlockTitle}>Code ({detectLanguage(codeBlocks[codeIdx])})</Text>
              <TouchableOpacity onPress={() => copyToClipboard(codeBlocks[codeIdx])}>
                <Copy size={14} color={colors.primary} />
              </TouchableOpacity>
            </View>
            <View style={styles.codeBlock}>
              <Text style={styles.codeText}>{codeBlocks[codeIdx]}</Text>
            </View>
          </View>
        );
        codeIdx++;
      }
    });

    return { elements, codeBlocks };
  };

  const copyToClipboard = async (text: string) => {
    // eslint-disable-next-line @typescript-eslint/no-var-requires
    const Clipboard: any = require('expo-clipboard');
    await Clipboard.setStringAsync(text);
    Alert.alert('Copied!', 'Code copied to clipboard');
  };

  const toggleLike = (messageId: string) => {
    setMessages((prev) =>
      prev.map((msg) => (msg.id === messageId ? { ...msg, isLiked: !msg.isLiked } : msg))
    );
  };

  const toggleBookmark = (messageId: string) => {
    setMessages((prev) =>
      prev.map((msg) => (msg.id === messageId ? { ...msg, isBookmarked: !msg.isBookmarked } : msg))
    );
  };


  // Tabs & Quick Actions (unchanged, but filtered)
  const qaTabs = [
    { id: 'all', title: 'All', icon: Filter, color: '#1d9bf0' },
    { id: 'question', title: 'Questions', icon: Lightbulb, color: '#7c3aed' },
    { id: 'code_review', title: 'Code Review', icon: Bug, color: '#ef4444' },
    { id: 'concept', title: 'Concepts', icon: BookOpen, color: '#10b981' },
  ];

  const quickActions: QuickAction[] = [
    {
      id: 'qa-1',
      title: 'Review my React hook',
      icon: Code,
      color: '#1d9bf0',
      prompt: 'Please review this React hook and suggest improvements:\n```tsx\nconst useThing = () => {\n  const [state, setState] = useState(0)\n  useEffect(() => {\n    // effect\n  }, [state])\n  return state\n}\n```',
      type: 'code_review',
    },
    {
      id: 'qa-2',
      title: 'Explain closures',
      icon: BookOpen,
      color: '#10b981',
      prompt: 'Explain JavaScript closures with a concise example and pitfalls.',
      type: 'concept',
    },
    {
      id: 'qa-3',
      title: 'Debug TypeError',
      icon: Bug,
      color: '#ef4444',
      prompt: 'I get TypeError: undefined is not a function when calling a callback. How to debug?',
      type: 'question',
    },
  ];

  // New: Filtered messages (implements tab filtering + search)
  const filteredMessages = useMemo(() => {
    return messages.filter((msg) => {
      const matchesTab = selectedTab === 'all' || msg.type === selectedTab;
      const matchesSearch = msg.text.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesTab && matchesSearch;
    });
  }, [messages, selectedTab, searchQuery]);

  // Auto-scroll near bottom
  const scrollToBottom = () => {
    scrollViewRef.current?.scrollToEnd({ animated: true });
  };

  useEffect(() => {
    scrollToBottom();
  }, [filteredMessages]);

  const handleContentSizeChange = () => {
    if (Platform.OS === 'web') {
      const scrollView = scrollViewRef.current;
      if (scrollView) {
        // Approximate near-bottom check
        scrollToBottom();
      }
    }
  };

  const sendMessage = async (text: string, type: 'question' | 'code_review' | 'concept' = 'question') => {
    if (!text.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: text.trim(),
      isUser: true,
      timestamp: new Date(),
      type,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setInputHeight(40);
    setIsTyping(true);

    try {
      let endpoint = '';
      let requestBody: any = {};

      switch (type) {
        case 'code_review':
          endpoint = '/api/v1/programming-qa/review-code';
          requestBody = {
            code_snippet: text,
            language: detectLanguage(text), // Fixed: Dynamic
          };
          break;
        case 'concept':
          endpoint = '/api/v1/programming-qa/explain-concept';
          requestBody = {
            concept: text,
            language: detectLanguage(text),
          };
          break;
        default:
          endpoint = '/api/v1/programming-qa/ask';
          requestBody = {
            question: text,
            context: 'Programming assistance',
          };
      }

      const url = `${BASE_URL}${endpoint}`;
      console.log('📡 [ProgrammingQA] Sending request to:', url);
      console.log('   Headers:', { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer [REDACTED]' } : {}) });

      const res = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify(requestBody),
      });

      if (res.ok) {
        const data = await res.json();
        const aiResponse: Message = {
          id: (Date.now() + 1).toString(),
          text: data?.response || 'No response received',
          isUser: false,
          timestamp: new Date(),
          type,
          suggestions: getSuggestionsForType(type),
          preview: `AI Response: ${data?.response?.substring(0, 100)}...`, // New: Preview
        };
        setMessages((prev) => [...prev, aiResponse]);

        // Track analytics session automatically
        try {
          const userId = token ? 'me' : 'anonymous';
          await fetch(`${BASE_URL}/api/v1/analytics/track-session?user_id=${encodeURIComponent(userId)}`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              ...(token ? { Authorization: `Bearer ${token}` } : {}),
            },
            body: JSON.stringify({
              course_id: 'programming-qa',
              lesson_id: type,
              duration_minutes: 1,
              watched_percentage: 0,
              difficulty_level: 'beginner',
            }),
          });
        } catch { }
      } else {
        throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      }
    } catch (error) {
      console.error('Error:', error);
      const errorResponse: Message = {
        id: (Date.now() + 1).toString(),
        text: "Sorry, connection issue. Try regenerating.",
        isUser: false,
        timestamp: new Date(),
        type,
        preview: 'Error: Regenerate for retry.',
      };
      setMessages((prev) => [...prev, errorResponse]);
    } finally {
      setIsTyping(false);
    }
  };

  // New: Regenerate last message
  const regenerateLast = () => {
    const lastUserMsg = messages.filter((m) => m.isUser).pop();
    if (lastUserMsg) {
      const normalizedType: 'question' | 'code_review' | 'concept' =
        lastUserMsg.type === 'code_review' || lastUserMsg.type === 'concept' ? lastUserMsg.type : 'question';
      sendMessage(lastUserMsg.text, normalizedType);
    }
  };

  const getSuggestionsForType = (type: 'question' | 'code_review' | 'concept'): string[] => {
    if (type === 'code_review') return ['Suggest refactors', 'Add tests', 'Check performance'];
    if (type === 'concept') return ['Give analogy', 'Provide code example', 'Common mistakes'];
    return ['Improve solution', 'Show alternatives', 'Provide complexity'];
  };

  const handleQuickAction = (action: QuickAction) => {
    sendMessage(action.prompt, action.type);
  };

  const handleSuggestion = (suggestion: string) => {
    sendMessage(suggestion, 'question');
  };

  // Fixed: Safe renderMessage with useMemo elements
  const renderMessage = (message: Message) => {
    const { elements } = formatMessageText(message.text);

    return (
      <View key={message.id} style={[styles.messageContainer, message.isUser && styles.userMessageContainer]}>
        <View style={[styles.messageAvatar, message.isUser ? styles.userAvatar : styles.botAvatar]}>
          {message.isUser ? <User size={16} color="#ffffff" /> : <Bot size={16} color="#ffffff" />}
        </View>
        <View style={[styles.messageContent, message.isUser ? styles.userMessage : styles.botMessage]}>
          <View style={styles.messageTextContainer}>{elements}</View>

          {/* New: Output Preview Header (Grok-like context) */}
          {!message.isUser && message.preview && (
            <View style={styles.previewHeader}>
              <Text style={styles.previewText}>{message.preview}</Text>
            </View>
          )}

          {/* Actions */}
          {!message.isUser && (
            <View style={styles.messageActions}>
              <TouchableOpacity style={styles.actionButton} onPress={() => toggleLike(message.id)}>
                <ThumbsUp size={16} color={message.isLiked ? colors.primary : '#71767b'} />
                <Text style={[styles.actionText, message.isLiked && styles.actionTextActive]}>
                  {message.isLiked ? 'Liked' : 'Like'}
                </Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.actionButton} onPress={() => toggleBookmark(message.id)}>
                <Star size={16} color={message.isBookmarked ? '#ffd700' : '#71767b'} />
                <Text style={[styles.actionText, message.isBookmarked && styles.actionTextActive]}>
                  {message.isBookmarked ? 'Saved' : 'Save'}
                </Text>
              </TouchableOpacity>
              {/* New: Regenerate */}
              <TouchableOpacity style={styles.actionButton} onPress={regenerateLast}>
                <RefreshCw size={16} color="#71767b" />
                <Text style={styles.actionText}>Regenerate</Text>
              </TouchableOpacity>
            </View>
          )}

          {/* Suggestions */}
          {message.suggestions && (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.suggestionsContainer}>
              {message.suggestions.map((suggestion, index) => (
                <TouchableOpacity key={index} style={styles.suggestionChip} onPress={() => handleSuggestion(suggestion)}>
                  <Text style={styles.suggestionText}>{suggestion}</Text>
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
    <KeyboardAvoidingView
      style={[styles.container]}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      {/* Optional Background */}
      {showStars && (
        <LinearGradient colors={['#000000', '#0a0a0f']} style={StyleSheet.absoluteFillObject} />
      )}

      {/* New: Sidebar (Grok-like navigation) */}
      <View style={[styles.sidebar, !showSidebar && styles.sidebarHidden]}>
        <TouchableOpacity style={styles.sidebarToggle} onPress={() => setShowSidebar(!showSidebar)}>
          {showSidebar ? <X size={20} color="#fff" /> : <Menu size={20} color="#fff" />}
        </TouchableOpacity>
        {showSidebar && (
          <View style={styles.sidebarContent}>
            {/* Search Bar */}
            <View style={styles.searchContainer}>
              <SearchIcon size={16} color="#71767b" />
              <TextInput
                style={styles.searchInput}
                placeholder="Search messages..."
                value={searchQuery}
                onChangeText={setSearchQuery}
              />
            </View>
            {/* Tabs */}
            <ScrollView horizontal ref={tabsScrollRef} style={styles.tabsScrollView}>
              {qaTabs.map((tab) => {
                const Icon = tab.icon;
                const isSelected = selectedTab === tab.id;
                return (
                  <TouchableOpacity
                    key={tab.id}
                    style={[styles.tabButton, isSelected && { backgroundColor: tab.color + '10' }]}
                    onPress={() => setSelectedTab(tab.id)}
                  >
                    <Icon size={18} color={isSelected ? tab.color : '#71767b'} />
                    <Text style={[styles.tabText, isSelected && { color: tab.color }]}>{tab.title}</Text>
                  </TouchableOpacity>
                );
              })}
            </ScrollView>
            {/* Quick Actions */}
            <View style={styles.quickActionsList}>
              {quickActions.map((action) => (
                <TouchableOpacity key={action.id} style={[styles.quickActionButton, { borderColor: action.color }]} onPress={() => handleQuickAction(action)}>
                  <action.icon size={18} color={action.color} />
                  <Text style={styles.quickActionText}>{action.title}</Text>
                </TouchableOpacity>
              ))}
            </View>
            {/* Theme Toggle */}
            <TouchableOpacity style={styles.themeToggle} onPress={() => setShowStars(!showStars)}>
              <Text style={styles.themeText}>Toggle Space Theme</Text>
            </TouchableOpacity>
          </View>
        )}
      </View>

      {/* Main Chat Area */}
      <View style={styles.mainContainer}>
        {/* Header (Minimal Grok-style) */}
        <View style={styles.header}>
          <View style={styles.headerContent}>
            <View style={styles.headerLeft}>
              <Code size={24} color="#ffffff" />
              <View>
                <Text style={styles.title}>Programming Q&A</Text>
                <Text style={styles.subtitle}>AI Code Assistant</Text>
              </View>
            </View>
            <View style={styles.headerRight}>
              <Text style={styles.statusText}>Edumate AI Tutor</Text>
            </View>
          </View>
        </View>

        {/* Messages */}
        <ScrollView
          ref={scrollViewRef}
          style={styles.messagesContainer}
          contentContainerStyle={styles.messagesContent}
          showsVerticalScrollIndicator={false}
          onContentSizeChange={handleContentSizeChange}
        >
          {filteredMessages.map(renderMessage)}
          {isTyping && (
            <View style={styles.typingIndicator}>
              <View style={styles.messageAvatar}>
                <Bot size={16} color="#ffffff" />
              </View>
              <View style={styles.typingContent}>
                <Text style={styles.typingText}>AI Tutor is thinking... (Preview: Analyzing code)</Text>
                <View style={styles.typingDots}>
                  <View style={styles.typingDot} />
                  <View style={styles.typingDot} />
                  <View style={styles.typingDot} />
                </View>
              </View>
            </View>
          )}
        </ScrollView>

        {/* Input (Sticky on web) */}
        <View style={[styles.inputContainer, Platform.OS === 'web' && styles.webInputContainer]}>
          <View style={[styles.inputWrapper, { height: inputHeight }]}>
            <TextInput
              style={styles.textInput}
              placeholder="Ask about code... (e.g., 'Debug this React hook')"
              value={inputText}
              onChangeText={setInputText}
              multiline
              maxLength={1000}
              onContentSizeChange={(e) => setInputHeight(Math.min(100, Math.max(40, e.nativeEvent.contentSize.height)))}
              onSubmitEditing={() => sendMessage(inputText)}
              returnKeyType="send"
              blurOnSubmit={false}
            />
            <TouchableOpacity
              style={[styles.sendButton, !inputText.trim() && styles.sendButtonDisabled]}
              onPress={() => sendMessage(inputText)}
              disabled={!inputText.trim()}
            >
              <Send size={20} color={!inputText.trim() ? '#71767b' : '#ffffff'} />
            </TouchableOpacity>
          </View>
          {/* New: Response Preview in Input */}
          {inputText && (
            <View style={styles.inputPreview}>
              <Text style={styles.inputPreviewText}>Preview: AI will respond to "{inputText.substring(0, 50)}..."</Text>
            </View>
          )}
        </View>
      </View>
    </KeyboardAvoidingView>
  );
}

// Updated Styles: Grok-inspired minimalism
const createStyles = (colors: any, isDesktop: boolean, isTablet: boolean, isMobile: boolean) =>
  StyleSheet.create({
    // ... (keep most original, but update for web/minimal)
    container: {
      flex: 1,
      backgroundColor: colors.background || '#000000',
      flexDirection: 'row', // New: For sidebar
    },
    sidebar: {
      width: 280,
      backgroundColor: '#000',
      padding: 20,
      borderRightWidth: 1,
      borderRightColor: '#1a1a1a',
    },
    sidebarHidden: {
      width: 0,
    },
    sidebarToggle: {
      alignSelf: 'flex-end',
      padding: 10,
    },
    sidebarContent: {
      flex: 1,
    },
    searchContainer: {
      flexDirection: 'row',
      backgroundColor: '#1a1a1a',
      borderRadius: 20,
      paddingHorizontal: 12,
      marginBottom: 20,
    },
    searchInput: {
      flex: 1,
      color: '#fff',
      paddingVertical: 8,
    },
    tabsScrollView: {
      marginBottom: 20,
    },
    tabButton: {
      flexDirection: 'row',
      alignItems: 'center',
      paddingHorizontal: 16,
      paddingVertical: 10,
      borderRadius: 20,
      borderWidth: 1,
      borderColor: '#1a1a1a',
      marginRight: 8,
      gap: 8,
    },
    tabText: {
      fontSize: 14,
      fontWeight: '600',
      color: '#71767b',
      fontFamily: Platform.OS === 'web' ? '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif' : undefined,
    },
    quickActionsList: {
      gap: 8,
      marginBottom: 20,
    },
    quickActionButton: {
      flexDirection: 'row',
      alignItems: 'center',
      padding: 12,
      borderRadius: 12,
      borderWidth: 1,
      gap: 8,
    },
    quickActionText: {
      fontSize: 14,
      color: '#fff',
      fontWeight: '500',
    },
    themeToggle: {
      padding: 12,
      borderRadius: 8,
      backgroundColor: '#1a1a1a',
    },
    themeText: {
      color: '#71767b',
      textAlign: 'center',
    },
    mainContainer: {
      flex: 1,
      maxWidth: isDesktop ? 800 : '100%',
      marginHorizontal: 'auto',
    },
    header: {
      paddingTop: 20,
      paddingBottom: 16,
      paddingHorizontal: 20,
      borderBottomWidth: 1,
      borderBottomColor: '#1a1a1a',
    },
    headerContent: {
      flexDirection: 'row',
      alignItems: 'center',
      justifyContent: 'space-between',
    },
    headerRight: {
      flexDirection: 'row',
      alignItems: 'center',
      gap: 8,
    },
    headerLeft: {
      flexDirection: 'row',
      alignItems: 'center',
      gap: 12,
    },
    title: {
      fontSize: 24,
      fontWeight: '700',
      color: '#fff',
      fontFamily: Platform.OS === 'web' ? '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif' : undefined,
    },
    subtitle: {
      fontSize: 14,
      color: '#71767b',
    },
    statusText: {
      color: '#00ff88',
      fontWeight: '500',
    },
    messagesContainer: {
      flex: 1,
      padding: 20,
    },
    messagesContent: {
      paddingBottom: 100,
    },
    messageContainer: {
      flexDirection: 'row',
      marginBottom: 16,
      alignItems: 'flex-start',
    },
    userMessageContainer: {
      flexDirection: 'row-reverse',
    },
    messageAvatar: {
      width: 32,
      height: 32,
      borderRadius: 16,
      alignItems: 'center',
      justifyContent: 'center',
      backgroundColor: 'rgba(29, 155, 240, 0.2)',
      borderWidth: 1,
      borderColor: '#1d9bf0',
      marginHorizontal: 8,
    },
    userAvatar: {
      backgroundColor: 'rgba(0, 255, 136, 0.2)',
      borderColor: '#00ff88',
    },
    botAvatar: {
      backgroundColor: 'rgba(29, 155, 240, 0.2)',
      borderColor: '#1d9bf0',
    },
    messageContent: {
      maxWidth: '75%',
    },
    botMessage: {
      backgroundColor: '#0d1117',
      padding: 12,
      borderRadius: 12,
      borderWidth: 1,
      borderColor: '#30363d',
      marginLeft: 4,
    },
    userMessage: {
      backgroundColor: '#1d9bf0',
      padding: 12,
      borderRadius: 12,
      marginRight: 4,
    },
    messageTextContainer: {
      marginBottom: 8,
    },
    messageText: {
      fontSize: 15,
      lineHeight: 22,
      color: '#fff',
    },
    // ... (code blocks same, but minimal shadows)
    codeBlockContainer: {
      marginVertical: 8,
      backgroundColor: '#161b22',
      borderRadius: 6,
      borderWidth: 1,
      borderColor: '#30363d',
      overflow: 'hidden',
    },
    codeBlockHeader: {
      flexDirection: 'row',
      justifyContent: 'space-between',
      alignItems: 'center',
      backgroundColor: '#21262d',
      padding: 8,
    },
    codeBlockTitle: {
      fontSize: 12,
      fontWeight: '600',
      color: '#58a6ff',
    },
    codeBlock: {
      padding: 12,
    },
    codeText: {
      fontSize: 13,
      fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
      color: '#c9d1d9',
      lineHeight: 18,
    },
    previewHeader: { // New
      backgroundColor: 'rgba(29, 155, 240, 0.1)',
      padding: 8,
      borderRadius: 6,
      marginBottom: 8,
    },
    previewText: {
      fontSize: 12,
      color: '#1d9bf0',
      fontStyle: 'italic',
    },
    messageActions: {
      flexDirection: 'row',
      marginTop: 8,
      gap: 12,
    },
    actionButton: {
      flexDirection: 'row',
      alignItems: 'center',
      gap: 4,
      paddingHorizontal: 8,
      paddingVertical: 4,
      borderRadius: 12,
      backgroundColor: 'rgba(255,255,255,0.05)',
    },
    actionText: {
      fontSize: 12,
      color: '#71767b',
      fontWeight: '500',
    },
    actionTextActive: {
      color: colors.primary,
    },
    suggestionsContainer: {
      marginTop: 8,
    },
    suggestionChip: {
      backgroundColor: 'rgba(29, 155, 240, 0.1)',
      paddingHorizontal: 12,
      paddingVertical: 6,
      borderRadius: 12,
      marginRight: 8,
      borderWidth: 1,
      borderColor: 'rgba(29, 155, 240, 0.2)',
    },
    suggestionText: {
      fontSize: 13,
      color: '#1d9bf0',
    },
    typingIndicator: {
      flexDirection: 'row',
      alignItems: 'flex-start',
      marginBottom: 16,
    },
    typingContent: {
      backgroundColor: '#0d1117',
      padding: 12,
      borderRadius: 12,
      marginLeft: 8,
      borderWidth: 1,
      borderColor: '#30363d',
      flex: 1,
    },
    typingText: {
      fontSize: 15,
      color: '#71767b',
      marginBottom: 8,
    },
    typingDots: {
      flexDirection: 'row',
      gap: 4,
    },
    typingDot: {
      width: 6,
      height: 6,
      borderRadius: 3,
      backgroundColor: '#71767b',
    },
    inputContainer: {
      padding: 20,
      backgroundColor: '#000',
      borderTopWidth: 1,
      borderTopColor: '#1a1a1a',
    },
    webInputContainer: {
      position: 'sticky',
      bottom: 0,
    },
    inputWrapper: {
      flexDirection: 'row',
      alignItems: 'flex-end',
      backgroundColor: '#0d1117',
      borderRadius: 20,
      paddingHorizontal: 16,
      paddingVertical: 12,
      borderWidth: 1,
      borderColor: '#30363d',
    },
    textInput: {
      flex: 1,
      fontSize: 15,
      color: '#fff',
      paddingVertical: 4,
      fontFamily: Platform.OS === 'web' ? '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif' : undefined,
    },
    sendButton: {
      width: 36,
      height: 36,
      borderRadius: 18,
      backgroundColor: '#1d9bf0',
      alignItems: 'center',
      justifyContent: 'center',
      marginLeft: 8,
    },
    sendButtonDisabled: {
      backgroundColor: 'rgba(255,255,255,0.1)',
    },
    inputPreview: { // New
      marginTop: 8,
      padding: 8,
      backgroundColor: 'rgba(255,255,255,0.05)',
      borderRadius: 6,
    },
    inputPreviewText: {
      fontSize: 12,
      color: '#71767b',
      fontStyle: 'italic',
    },
    // Responsive
    desktopContainer: { paddingHorizontal: 0 },
    tabletContainer: { maxWidth: 768 },
    mobileContainer: { marginLeft: 0 },
  });