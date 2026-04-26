import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { chatbotAPI } from '@/lib/api'
import { XMarkIcon, DocumentTextIcon } from '@heroicons/react/24/outline'

interface Props {
  open: boolean
  onClose: () => void
  conversationId?: string
  onAnalyzed?: () => void
}

export default function PrescriptionModal({ open, onClose, conversationId, onAnalyzed }: Props) {
  const [text, setText] = useState('')
  const [result, setResult] = useState<Record<string, any> | null>(null)

  const analyze = useMutation({
    mutationFn: () => chatbotAPI.analyzePrescription(text, conversationId),
    onSuccess: (res) => {
      setResult(res.data)
      onAnalyzed?.()
    },
  })

  const handleClose = () => {
    onClose()
    setResult(null)
    setText('')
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
            <div className="flex items-center justify-between p-5 border-b dark:border-slate-700 bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-900/20 dark:to-blue-900/20">
              <div className="flex items-center gap-2">
                <DocumentTextIcon className="w-5 h-5 text-purple-500" />
                <h2 className="font-semibold text-gray-900 dark:text-white">Prescription Analyzer</h2>
              </div>
              <button onClick={handleClose} className="p-1 rounded-lg hover:bg-white/60 dark:hover:bg-slate-700 transition">
                <XMarkIcon className="w-5 h-5 text-gray-500" />
              </button>
            </div>

            <div className="p-5 max-h-[75vh] overflow-y-auto">
              {!result ? (
                <>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
                    Paste your prescription text or list your medications. The AI will explain what each medication does, possible side effects, and questions to ask your doctor.
                  </p>
                  <textarea
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    rows={6}
                    placeholder={`e.g.\nAmoxicillin 500mg — 3x daily for 7 days\nIbuprofen 400mg — as needed for pain\nOmeprazole 20mg — once daily before breakfast`}
                    className="w-full p-3 rounded-xl border border-gray-200 dark:border-slate-600 bg-white dark:bg-slate-700 text-sm text-gray-900 dark:text-white resize-none focus:ring-2 focus:ring-purple-400 outline-none font-mono"
                  />
                  <button
                    onClick={() => analyze.mutate()}
                    disabled={!text.trim() || analyze.isPending}
                    className="mt-3 w-full py-2.5 rounded-xl bg-gradient-to-r from-purple-500 to-blue-500 text-white font-medium text-sm disabled:opacity-50 hover:opacity-90 transition flex items-center justify-center gap-2"
                  >
                    {analyze.isPending ? (
                      <span className="flex gap-1">
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce" />
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce [animation-delay:0.15s]" />
                        <span className="w-2 h-2 bg-white rounded-full animate-bounce [animation-delay:0.3s]" />
                      </span>
                    ) : 'Analyze Prescription'}
                  </button>
                  {analyze.isError && (
                    <p className="mt-2 text-xs text-red-500 text-center">Analysis failed. Please try again.</p>
                  )}
                  <p className="mt-3 text-xs text-gray-400 text-center">
                    {conversationId ? '💬 Results will also appear in your chat.' : 'Results are shown below only.'}
                  </p>
                </>
              ) : (
                <div className="space-y-4">
                  {result.summary && (
                    <div className="p-3 bg-purple-50 dark:bg-purple-900/20 rounded-xl border border-purple-100 dark:border-purple-800">
                      <p className="text-sm text-purple-800 dark:text-purple-300">{result.summary}</p>
                    </div>
                  )}

                  {/* Medications */}
                  {result.medications?.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Your Medications</p>
                      <div className="space-y-3">
                        {result.medications.map((med: any, i: number) => (
                          <div key={i} className="p-3 bg-white dark:bg-slate-700/60 rounded-xl border border-gray-100 dark:border-slate-600">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-lg">💊</span>
                              <span className="font-semibold text-gray-900 dark:text-white text-sm">{med.name}</span>
                            </div>
                            {med.purpose && <p className="text-xs text-gray-600 dark:text-gray-300 mb-1"><span className="font-medium">Purpose:</span> {med.purpose}</p>}
                            {med.common_side_effects?.length > 0 && (
                              <p className="text-xs text-gray-600 dark:text-gray-300 mb-1">
                                <span className="font-medium">Watch for:</span> {med.common_side_effects.join(', ')}
                              </p>
                            )}
                            {med.important_notes && (
                              <p className="text-xs text-orange-600 dark:text-orange-400 font-medium">⚠️ {med.important_notes}</p>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Lifestyle */}
                  {result.lifestyle_advice?.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Lifestyle Tips</p>
                      {result.lifestyle_advice.map((tip: string, i: number) => (
                        <p key={i} className="text-sm text-gray-700 dark:text-gray-300 mb-1">🌿 {tip}</p>
                      ))}
                    </div>
                  )}

                  {/* Questions */}
                  {result.questions_to_ask_doctor?.length > 0 && (
                    <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-800">
                      <p className="text-xs font-semibold text-blue-600 dark:text-blue-400 uppercase tracking-wide mb-2">Ask Your Doctor</p>
                      {result.questions_to_ask_doctor.map((q: string, i: number) => (
                        <p key={i} className="text-sm text-blue-700 dark:text-blue-300 mb-1">• {q}</p>
                      ))}
                    </div>
                  )}

                  <button onClick={() => { setResult(null); setText('') }} className="w-full py-2 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 transition">
                    ← Analyze another prescription
                  </button>

                  <p className="text-xs text-gray-400 text-center">⚕️ Always follow your doctor's instructions above all else.</p>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
