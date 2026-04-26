import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { chatbotAPI } from '@/lib/api'
import { XMarkIcon, ClipboardDocumentIcon, CheckIcon } from '@heroicons/react/24/outline'

interface Props {
  open: boolean
  onClose: () => void
  conversationId: string
}

const SENTIMENT_COLOR: Record<string, string> = {
  calm: 'text-green-600 dark:text-green-400',
  anxious: 'text-yellow-600 dark:text-yellow-400',
  distressed: 'text-orange-600 dark:text-orange-400',
  urgent: 'text-red-600 dark:text-red-400',
}

const SENTIMENT_EMOJI: Record<string, string> = {
  calm: '😌', anxious: '😟', distressed: '😰', urgent: '🚨',
}

export default function VisitSummaryModal({ open, onClose, conversationId }: Props) {
  const [summary, setSummary] = useState<Record<string, any> | null>(null)
  const [copied, setCopied] = useState(false)

  const generate = useMutation({
    mutationFn: () => chatbotAPI.getVisitSummary(conversationId),
    onSuccess: (res) => setSummary(res.data),
  })

  const handleOpen = () => {
    if (!summary && !generate.isPending) generate.mutate()
  }

  const handleClose = () => {
    onClose()
    setSummary(null)
    generate.reset()
    setCopied(false)
  }

  const handleCopy = () => {
    if (!summary) return
    const text = [
      `PATIENT PRE-VISIT BRIEF`,
      `Chief Concern: ${summary.chief_concern}`,
      summary.reported_symptoms?.length ? `Symptoms: ${summary.reported_symptoms.join(', ')}` : '',
      summary.symptom_duration ? `Duration: ${summary.symptom_duration}` : '',
      summary.medications_mentioned?.length ? `Medications: ${summary.medications_mentioned.join(', ')}` : '',
      summary.red_flags_mentioned?.length ? `Red Flags: ${summary.red_flags_mentioned.join(', ')}` : '',
      summary.patient_questions?.length ? `Patient Questions:\n${summary.patient_questions.map((q: string) => `  • ${q}`).join('\n')}` : '',
      `Summary: ${summary.summary_note}`,
    ].filter(Boolean).join('\n')

    navigator.clipboard.writeText(text).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  return (
    <AnimatePresence>
      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={handleClose}
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95 }}
            onAnimationComplete={handleOpen}
            className="relative w-full max-w-lg bg-white dark:bg-slate-800 rounded-2xl shadow-2xl overflow-hidden"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-5 border-b dark:border-slate-700 bg-gradient-to-r from-teal-50 to-cyan-50 dark:from-teal-900/20 dark:to-cyan-900/20">
              <div className="flex items-center gap-2">
                <span className="text-xl">📋</span>
                <h2 className="font-semibold text-gray-900 dark:text-white">Visit Prep Summary</h2>
              </div>
              <div className="flex items-center gap-2">
                {summary && (
                  <button
                    onClick={handleCopy}
                    className="flex items-center gap-1 px-3 py-1.5 text-xs font-medium rounded-lg bg-white dark:bg-slate-700 border border-gray-200 dark:border-slate-600 text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-slate-600 transition"
                  >
                    {copied ? <CheckIcon className="w-3.5 h-3.5 text-green-500" /> : <ClipboardDocumentIcon className="w-3.5 h-3.5" />}
                    {copied ? 'Copied!' : 'Copy'}
                  </button>
                )}
                <button onClick={handleClose} className="p-1 rounded-lg hover:bg-white/60 dark:hover:bg-slate-700 transition">
                  <XMarkIcon className="w-5 h-5 text-gray-500" />
                </button>
              </div>
            </div>

            <div className="p-5 max-h-[75vh] overflow-y-auto">
              {generate.isPending && (
                <div className="flex flex-col items-center justify-center py-12 gap-3">
                  <div className="flex gap-1.5">
                    {[0, 1, 2].map(i => (
                      <span key={i} className="w-2.5 h-2.5 bg-teal-500 rounded-full animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />
                    ))}
                  </div>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Analyzing your conversation…</p>
                </div>
              )}

              {generate.isError && (
                <div className="text-center py-8">
                  <p className="text-sm text-red-500 mb-3">Failed to generate summary. Please try again.</p>
                  <button onClick={() => generate.mutate()} className="text-sm text-teal-500 hover:underline">Retry</button>
                </div>
              )}

              {summary && (
                <div className="space-y-4">
                  {/* Chief concern */}
                  <div className="p-4 bg-teal-50 dark:bg-teal-900/20 rounded-xl border border-teal-100 dark:border-teal-800">
                    <p className="text-xs font-semibold text-teal-600 dark:text-teal-400 uppercase tracking-wide mb-1">Chief Concern</p>
                    <p className="text-sm font-medium text-gray-900 dark:text-white">{summary.chief_concern || 'Not mentioned'}</p>
                  </div>

                  {/* Sentiment */}
                  {summary.patient_sentiment && (
                    <div className="flex items-center gap-2">
                      <span className="text-lg">{SENTIMENT_EMOJI[summary.patient_sentiment] || '😐'}</span>
                      <p className="text-sm">
                        Patient sentiment: <span className={`font-semibold capitalize ${SENTIMENT_COLOR[summary.patient_sentiment] || ''}`}>{summary.patient_sentiment}</span>
                      </p>
                    </div>
                  )}

                  {/* Reported symptoms */}
                  {summary.reported_symptoms?.length > 0 && (
                    <InfoBlock title="Reported Symptoms" items={summary.reported_symptoms} color="red" />
                  )}

                  {summary.symptom_duration && summary.symptom_duration !== 'Not mentioned' && (
                    <div>
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-1">Duration</p>
                      <p className="text-sm text-gray-700 dark:text-gray-300">⏱️ {summary.symptom_duration}</p>
                    </div>
                  )}

                  {summary.denied_symptoms?.length > 0 && summary.denied_symptoms[0] !== 'Not mentioned' && (
                    <InfoBlock title="Denied Symptoms" items={summary.denied_symptoms} color="gray" />
                  )}

                  {summary.medications_mentioned?.length > 0 && summary.medications_mentioned[0] !== 'Not mentioned' && (
                    <InfoBlock title="Medications Mentioned" items={summary.medications_mentioned} color="purple" />
                  )}

                  {/* Red flags */}
                  {summary.red_flags_mentioned?.length > 0 && summary.red_flags_mentioned[0] !== 'Not mentioned' && (
                    <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-xl border border-red-200 dark:border-red-800">
                      <p className="text-xs font-semibold text-red-600 dark:text-red-400 uppercase tracking-wide mb-1">⚠️ Red Flags</p>
                      {summary.red_flags_mentioned.map((f: string, i: number) => (
                        <p key={i} className="text-sm text-red-700 dark:text-red-300">• {f}</p>
                      ))}
                    </div>
                  )}

                  {/* Patient questions */}
                  {summary.patient_questions?.length > 0 && (
                    <InfoBlock title="Patient's Questions for Doctor" items={summary.patient_questions} color="blue" />
                  )}

                  {/* Summary note */}
                  {summary.summary_note && (
                    <div className="p-4 bg-gray-50 dark:bg-slate-700/50 rounded-xl border border-gray-200 dark:border-slate-600">
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Clinical Summary</p>
                      <p className="text-sm text-gray-700 dark:text-gray-300 italic">{summary.summary_note}</p>
                    </div>
                  )}

                  <p className="text-xs text-gray-400 text-center">Share this brief with your doctor before your appointment.</p>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}

function InfoBlock({ title, items, color }: { title: string; items: string[]; color: string }) {
  const colors: Record<string, string> = {
    red: 'text-red-600 dark:text-red-400',
    gray: 'text-gray-500 dark:text-gray-400',
    purple: 'text-purple-600 dark:text-purple-400',
    blue: 'text-blue-600 dark:text-blue-400',
  }
  return (
    <div>
      <p className={`text-xs font-semibold uppercase tracking-wide mb-2 ${colors[color] || colors.gray}`}>{title}</p>
      <div className="flex flex-wrap gap-2">
        {items.map((item: string, i: number) => (
          <span key={i} className="px-2.5 py-1 bg-gray-100 dark:bg-slate-700 text-gray-700 dark:text-gray-300 rounded-lg text-sm">
            {item}
          </span>
        ))}
      </div>
    </div>
  )
}
