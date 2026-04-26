/**
 * AI Chat page — with medical guardrail, symptom checker,
 * prescription analyzer, and visit prep summary.
 */

import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { format } from 'date-fns'
import { chatbotAPI } from '@/lib/api'
import { useChatStore } from '@/stores/chatStore'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import usePageTitle from '@/hooks/usePageTitle'
import SymptomCheckerModal from '@/components/chat/SymptomCheckerModal'
import PrescriptionModal from '@/components/chat/PrescriptionModal'
import VisitSummaryModal from '@/components/chat/VisitSummaryModal'
import {
  PaperAirplaneIcon,
  SparklesIcon,
  UserCircleIcon,
  ArrowPathIcon,
  LightBulbIcon,
  HeartIcon,
  BeakerIcon,
  ExclamationTriangleIcon,
  DocumentTextIcon,
  ClipboardDocumentListIcon,
  ShieldExclamationIcon,
} from '@heroicons/react/24/outline'

const quickActions = [
  { icon: LightBulbIcon, text: 'General health tips', color: 'bg-yellow-100 text-yellow-600' },
  { icon: HeartIcon, text: 'Heart health advice', color: 'bg-red-100 text-red-600' },
  { icon: BeakerIcon, text: 'Medicine information', color: 'bg-purple-100 text-purple-600' },
  { icon: ExclamationTriangleIcon, text: 'Check my symptoms', color: 'bg-orange-100 text-orange-600' },
]

export default function Chat() {
  usePageTitle('AI Health Assistant')
  const navigate = useNavigate()
  const [input, setInput] = useState('')
  const [showSymptoms, setShowSymptoms] = useState(false)
  const [showPrescription, setShowPrescription] = useState(false)
  const [showVisitSummary, setShowVisitSummary] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const {
    messages,
    conversationId,
    isLoading,
    addMessage,
    setConversationId,
    setLoading,
    updateLastMessage,
    clearMessages,
  } = useChatStore()

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = useMutation({
    mutationFn: (message: string) =>
      chatbotAPI.sendMessage(message, conversationId || undefined),
    onSuccess: (response) => {
      const data = response.data
      setConversationId(data.conversation_id)
      updateLastMessage(data.content)
    },
    onError: () => {
      updateLastMessage('Sorry, I encountered an error. Please try again.')
    },
    onSettled: () => setLoading(false),
  })

  const handleSend = () => {
    if (!input.trim() || isLoading) return
    const message = input.trim()
    setInput('')
    addMessage({ role: 'user', content: message })
    addMessage({ role: 'assistant', content: '', isLoading: true })
    setLoading(true)
    sendMessage.mutate(message)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleQuickAction = (text: string) => {
    if (text === 'Check my symptoms') {
      setShowSymptoms(true)
      return
    }
    setInput(text)
    inputRef.current?.focus()
  }

  const handleFindDoctors = (specialty: string) => {
    navigate(`/doctors?specialty=${encodeURIComponent(specialty)}`)
  }

  const userMessageCount = messages.filter(m => m.role === 'user').length

  return (
    <div className="h-[calc(100vh-4.5rem)] flex flex-col overflow-hidden">
      <div className="container mx-auto px-2 sm:px-4 py-2 sm:py-4 flex-1 flex flex-col max-w-4xl overflow-hidden">

        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center justify-between mb-4"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 gradient-bg rounded-full flex items-center justify-center">
              <SparklesIcon className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-semibold text-gray-900 dark:text-white">
                Chikitsa AI Assistant
              </h1>
              <p className="text-xs text-gray-500 dark:text-gray-400 flex items-center gap-1">
                <ShieldExclamationIcon className="w-3 h-3 text-green-500" />
                Medical queries only
              </p>
            </div>
          </div>

          {/* Header action buttons */}
          <div className="flex items-center gap-2">
            {conversationId && userMessageCount >= 2 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowVisitSummary(true)}
                leftIcon={<ClipboardDocumentListIcon className="w-4 h-4" />}
                className="hidden sm:flex text-teal-600 dark:text-teal-400"
              >
                Visit Brief
              </Button>
            )}
            {messages.length > 0 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={clearMessages}
                leftIcon={<ArrowPathIcon className="w-4 h-4" />}
              >
                New Chat
              </Button>
            )}
          </div>
        </motion.div>

        {/* Chat Area */}
        <Card variant="bordered" padding="none" className="flex-1 flex flex-col overflow-hidden">

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 ? (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="h-full flex flex-col items-center justify-center text-center p-8"
              >
                <div className="w-20 h-20 gradient-bg rounded-full flex items-center justify-center mb-4">
                  <SparklesIcon className="w-10 h-10 text-white" />
                </div>
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                  How can I help you today?
                </h2>
                <p className="text-gray-500 dark:text-gray-400 mb-8 max-w-md text-sm">
                  Ask me health questions, check your symptoms, analyze a prescription, or get a visit prep summary.
                </p>

                {/* Quick Actions */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-md w-full px-2 sm:px-0">
                  {quickActions.map((action, index) => (
                    <motion.button
                      key={action.text}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: index * 0.1 }}
                      onClick={() => handleQuickAction(action.text)}
                      className="flex items-center gap-3 p-4 rounded-xl bg-white/40 dark:bg-slate-800/40 backdrop-blur-lg border border-white/40 dark:border-slate-700 hover:bg-white/60 dark:hover:bg-slate-700/60 transition-all text-left shadow-sm"
                    >
                      <div className={`w-10 h-10 rounded-lg ${action.color} flex items-center justify-center`}>
                        <action.icon className="w-5 h-5" />
                      </div>
                      <span className="text-sm font-medium text-gray-700 dark:text-gray-200">{action.text}</span>
                    </motion.button>
                  ))}
                </div>

                {/* Feature pills */}
                <div className="flex flex-wrap justify-center gap-2 mt-6">
                  <button
                    onClick={() => setShowSymptoms(true)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-orange-200 dark:border-orange-800 bg-orange-50 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400 text-xs font-medium hover:bg-orange-100 dark:hover:bg-orange-900/40 transition"
                  >
                    <ExclamationTriangleIcon className="w-3.5 h-3.5" />
                    Symptom Checker
                  </button>
                  <button
                    onClick={() => setShowPrescription(true)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-purple-200 dark:border-purple-800 bg-purple-50 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400 text-xs font-medium hover:bg-purple-100 dark:hover:bg-purple-900/40 transition"
                  >
                    <DocumentTextIcon className="w-3.5 h-3.5" />
                    Analyze Prescription
                  </button>
                </div>
              </motion.div>
            ) : (
              <AnimatePresence initial={false}>
                {messages.map((message) => (
                  <motion.div
                    key={message.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    className={`flex gap-3 ${message.role === 'user' ? 'flex-row-reverse' : ''}`}
                  >
                    <div className="flex-shrink-0">
                      {message.role === 'user' ? (
                        <div className="w-8 h-8 rounded-full bg-gray-200 dark:bg-slate-600 flex items-center justify-center">
                          <UserCircleIcon className="w-5 h-5 text-gray-500 dark:text-gray-300" />
                        </div>
                      ) : (
                        <div className="w-8 h-8 rounded-full gradient-bg flex items-center justify-center">
                          <SparklesIcon className="w-4 h-4 text-white" />
                        </div>
                      )}
                    </div>

                    <div className={`max-w-[85%] sm:max-w-[75%] rounded-2xl px-3 sm:px-4 py-2.5 sm:py-3 ${
                      message.role === 'user'
                        ? 'bg-primary-500 text-white rounded-tr-none'
                        : 'bg-white/50 dark:bg-slate-800/50 backdrop-blur-lg border border-white/40 dark:border-slate-700 text-gray-800 dark:text-gray-200 rounded-tl-none shadow-sm'
                    }`}>
                      {message.isLoading ? (
                        <div className="flex gap-1.5">
                          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0.2s]" />
                          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0.4s]" />
                        </div>
                      ) : (
                        <>
                          <p className="whitespace-pre-wrap text-sm">{message.content}</p>
                          <p className={`text-xs mt-1 ${message.role === 'user' ? 'text-primary-200' : 'text-gray-400'}`}>
                            {format(new Date(message.timestamp), 'h:mm a')}
                          </p>
                        </>
                      )}
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Disclaimer */}
          <div className="px-4 py-2 bg-yellow-50 dark:bg-yellow-500/10 border-t border-yellow-100 dark:border-yellow-500/20">
            <p className="text-xs text-yellow-700 dark:text-yellow-300 text-center">
              ⚠️ This AI provides general health information only. Always consult a qualified healthcare professional for medical advice.
            </p>
          </div>

          {/* Input row */}
          <div className="p-2 sm:p-4 border-t dark:border-slate-700 bg-white/60 dark:bg-slate-800/60 backdrop-blur-xl">
            {/* Feature toolbar */}
            <div className="flex items-center gap-2 mb-2">
              <button
                onClick={() => setShowSymptoms(true)}
                title="Symptom Checker"
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-orange-600 dark:text-orange-400 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-800 hover:bg-orange-100 dark:hover:bg-orange-900/40 transition"
              >
                <ExclamationTriangleIcon className="w-3.5 h-3.5" />
                Symptoms
              </button>
              <button
                onClick={() => setShowPrescription(true)}
                title="Prescription Analyzer"
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-purple-600 dark:text-purple-400 bg-purple-50 dark:bg-purple-900/20 border border-purple-200 dark:border-purple-800 hover:bg-purple-100 dark:hover:bg-purple-900/40 transition"
              >
                <DocumentTextIcon className="w-3.5 h-3.5" />
                Prescription
              </button>
              {conversationId && userMessageCount >= 2 && (
                <button
                  onClick={() => setShowVisitSummary(true)}
                  title="Visit Prep Summary"
                  className="flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-teal-600 dark:text-teal-400 bg-teal-50 dark:bg-teal-900/20 border border-teal-200 dark:border-teal-800 hover:bg-teal-100 dark:hover:bg-teal-900/40 transition"
                >
                  <ClipboardDocumentListIcon className="w-3.5 h-3.5" />
                  Visit Brief
                </button>
              )}
            </div>

            <div className="flex gap-2 sm:gap-3">
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask a health question…"
                className="flex-1 px-3 sm:px-4 py-2.5 sm:py-3 border border-gray-300 dark:border-slate-600 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none text-sm dark:bg-slate-700 dark:text-white"
                disabled={isLoading}
              />
              <Button
                onClick={handleSend}
                disabled={!input.trim() || isLoading}
                className="px-3 sm:px-6"
                rightIcon={<PaperAirplaneIcon className="w-5 h-5" />}
              >
                <span className="hidden sm:inline">Send</span>
              </Button>
            </div>
          </div>
        </Card>
      </div>

      {/* Modals */}
      <SymptomCheckerModal
        open={showSymptoms}
        onClose={() => setShowSymptoms(false)}
        onFindDoctors={handleFindDoctors}
      />
      <PrescriptionModal
        open={showPrescription}
        onClose={() => setShowPrescription(false)}
        conversationId={conversationId || undefined}
        onAnalyzed={() => {/* chat store refreshes automatically via new message */}}
      />
      {conversationId && (
        <VisitSummaryModal
          open={showVisitSummary}
          onClose={() => setShowVisitSummary(false)}
          conversationId={conversationId}
        />
      )}
    </div>
  )
}
