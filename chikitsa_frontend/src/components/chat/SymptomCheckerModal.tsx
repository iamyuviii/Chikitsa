import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { chatbotAPI } from '@/lib/api'
import {
  XMarkIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ArrowRightIcon,
} from '@heroicons/react/24/outline'

interface Props {
  open: boolean
  onClose: () => void
  onFindDoctors?: (specialty: string) => void
}

const SEVERITY_STYLES: Record<string, string> = {
  low: 'bg-green-100 text-green-800 dark:bg-green-900/40 dark:text-green-300',
  moderate: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/40 dark:text-yellow-300',
  high: 'bg-orange-100 text-orange-800 dark:bg-orange-900/40 dark:text-orange-300',
  critical: 'bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300',
}

const URGENCY_ICON: Record<string, string> = {
  self_care: '🌿',
  book_within_week: '📅',
  book_within_48h: '⚠️',
  visit_er_now: '🚨',
}

export default function SymptomCheckerModal({ open, onClose, onFindDoctors }: Props) {
  const [symptoms, setSymptoms] = useState('')
  const [result, setResult] = useState<Record<string, any> | null>(null)

  const analyze = useMutation({
    mutationFn: () => chatbotAPI.analyzeSymptoms(symptoms),
    onSuccess: (res) => setResult(res.data),
  })

  const handleClose = () => {
    onClose()
    setResult(null)
    setSymptoms('')
    analyze.reset()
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
            className="relative w-full max-w-lg bg-white dark:bg-slate-800 rounded-2xl shadow-2xl overflow-hidden"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-5 border-b dark:border-slate-700 bg-gradient-to-r from-orange-50 to-red-50 dark:from-orange-900/20 dark:to-red-900/20">
              <div className="flex items-center gap-2">
                <ExclamationTriangleIcon className="w-5 h-5 text-orange-500" />
                <h2 className="font-semibold text-gray-900 dark:text-white">AI Symptom Checker</h2>
              </div>
              <button onClick={handleClose} className="p-1 rounded-lg hover:bg-white/60 dark:hover:bg-slate-700 transition">
                <XMarkIcon className="w-5 h-5 text-gray-500" />
              </button>
            </div>

            <div className="p-5 max-h-[75vh] overflow-y-auto">
              {!result ? (
                <>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
                    Describe your symptoms in detail — include duration, severity, and any related factors.
                  </p>
                  <textarea
                    value={symptoms}
                    onChange={(e) => setSymptoms(e.target.value)}
                    rows={4}
                    placeholder="e.g. I have had a throbbing headache for 2 days, mostly on the right side, with nausea and sensitivity to light..."
                    className="w-full p-3 rounded-xl border border-gray-200 dark:border-slate-600 bg-white dark:bg-slate-700 text-sm text-gray-900 dark:text-white resize-none focus:ring-2 focus:ring-orange-400 outline-none"
                  />
                  <button
                    onClick={() => analyze.mutate()}
                    disabled={!symptoms.trim() || analyze.isPending}
                    className="mt-3 w-full py-2.5 rounded-xl bg-gradient-to-r from-orange-500 to-red-500 text-white font-medium text-sm disabled:opacity-50 hover:opacity-90 transition flex items-center justify-center gap-2"
                  >
                    {analyze.isPending ? (
                      <span className="flex gap-1">
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce" />
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce [animation-delay:0.15s]" />
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce [animation-delay:0.3s]" />
                      </span>
                    ) : 'Analyze Symptoms'}
                  </button>
                  {analyze.isError && (
                    <p className="mt-2 text-xs text-red-500 text-center">Analysis failed. Please try again.</p>
                  )}
                </>
              ) : (
                <div className="space-y-4">
                  {/* Severity badge */}
                  <div className="flex items-center justify-between">
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold uppercase tracking-wide ${SEVERITY_STYLES[result.severity] || SEVERITY_STYLES.moderate}`}>
                      {result.severity} severity
                    </span>
                    <span className="text-2xl">{URGENCY_ICON[result.urgency] || '⚠️'}</span>
                  </div>

                  {result.severity_explanation && (
                    <p className="text-sm text-gray-700 dark:text-gray-300 bg-gray-50 dark:bg-slate-700/50 rounded-lg p-3">
                      {result.severity_explanation}
                    </p>
                  )}

                  {/* Urgency */}
                  {result.urgency_message && (
                    <div className="flex items-start gap-2 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-800">
                      <span className="text-blue-500 mt-0.5">💡</span>
                      <p className="text-sm text-blue-700 dark:text-blue-300">{result.urgency_message}</p>
                    </div>
                  )}

                  {/* Red flags */}
                  {result.red_flags?.length > 0 && (
                    <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-xl border border-red-200 dark:border-red-800">
                      <p className="text-xs font-semibold text-red-600 dark:text-red-400 mb-1">⚠️ Red Flags</p>
                      {result.red_flags.map((f: string, i: number) => (
                        <p key={i} className="text-sm text-red-700 dark:text-red-300">• {f}</p>
                      ))}
                    </div>
                  )}

                  {/* Possible conditions */}
                  {result.possible_conditions?.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Possible Conditions</p>
                      <div className="flex flex-wrap gap-2">
                        {result.possible_conditions.map((c: string, i: number) => (
                          <span key={i} className="px-2.5 py-1 bg-gray-100 dark:bg-slate-700 text-gray-700 dark:text-gray-300 rounded-lg text-sm">
                            {c}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Immediate steps */}
                  {result.immediate_steps?.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Immediate Steps</p>
                      {result.immediate_steps.map((s: string, i: number) => (
                        <div key={i} className="flex items-start gap-2 mb-1">
                          <CheckCircleIcon className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
                          <p className="text-sm text-gray-700 dark:text-gray-300">{s}</p>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* CTA */}
                  {result.recommended_specialty && (
                    <button
                      onClick={() => { onFindDoctors?.(result.recommended_specialty); handleClose() }}
                      className="w-full py-3 rounded-xl bg-gradient-to-r from-primary-500 to-primary-600 text-white font-medium text-sm flex items-center justify-center gap-2 hover:opacity-90 transition"
                    >
                      Find a {result.recommended_specialty}
                      <ArrowRightIcon className="w-4 h-4" />
                    </button>
                  )}

                  <button onClick={() => { setResult(null); setSymptoms('') }} className="w-full py-2 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 transition">
                    ← Check different symptoms
                  </button>

                  <p className="text-xs text-gray-400 text-center">
                    ⚕️ This is AI triage only — always consult a doctor for proper diagnosis.
                  </p>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
