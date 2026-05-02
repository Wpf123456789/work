import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type {
  JobAnalysisResult,
  ResumeExtractionResult,
  CapabilityMappingResult,
  ResumeOptimizationResult,
  MockInterviewResult,
  PreparationPlanningResult,
  Resume,
  JobPosting,
  User
} from '@/types'

export const useJobStore = defineStore('job', () => {
  const currentJobAnalysis = ref<JobAnalysisResult | null>(null)
  const jobPostings = ref<JobPosting[]>([])
  const isAnalyzing = ref(false)

  const setJobAnalysis = (result: JobAnalysisResult) => {
    currentJobAnalysis.value = result
  }

  const addJobPosting = (job: JobPosting) => {
    jobPostings.value.push(job)
  }

  const removeJobPosting = (id: string) => {
    const index = jobPostings.value.findIndex(j => j.id === id)
    if (index > -1) {
      jobPostings.value.splice(index, 1)
    }
  }

  return {
    currentJobAnalysis,
    jobPostings,
    isAnalyzing,
    setJobAnalysis,
    addJobPosting,
    removeJobPosting
  }
})

export const useResumeStore = defineStore('resume', () => {
  const currentResume = ref<Resume | null>(null)
  const extractionResult = ref<ResumeExtractionResult | null>(null)
  const optimizationResult = ref<ResumeOptimizationResult | null>(null)
  const resumes = ref<Resume[]>([])
  const isProcessing = ref(false)

  const setCurrentResume = (resume: Resume) => {
    currentResume.value = resume
  }

  const setExtractionResult = (result: ResumeExtractionResult) => {
    extractionResult.value = result
  }

  const setOptimizationResult = (result: ResumeOptimizationResult) => {
    optimizationResult.value = result
  }

  const addResume = (resume: Resume) => {
    resumes.value.push(resume)
  }

  const updateResume = (id: string, updates: Partial<Resume>) => {
    const index = resumes.value.findIndex(r => r.id === id)
    if (index > -1) {
      resumes.value[index] = { ...resumes.value[index], ...updates }
    }
  }

  const removeResume = (id: string) => {
    const index = resumes.value.findIndex(r => r.id === id)
    if (index > -1) {
      resumes.value.splice(index, 1)
    }
  }

  return {
    currentResume,
    extractionResult,
    optimizationResult,
    resumes,
    isProcessing,
    setCurrentResume,
    setExtractionResult,
    setOptimizationResult,
    addResume,
    updateResume,
    removeResume
  }
})

export const useAnalysisStore = defineStore('analysis', () => {
  const capabilityMapping = ref<CapabilityMappingResult | null>(null)
  const mockInterview = ref<MockInterviewResult | null>(null)
  const preparationPlan = ref<PreparationPlanningResult | null>(null)
  const isAnalyzing = ref(false)

  const setCapabilityMapping = (result: CapabilityMappingResult) => {
    capabilityMapping.value = result
  }

  const setMockInterview = (result: MockInterviewResult) => {
    mockInterview.value = result
  }

  const setPreparationPlan = (result: PreparationPlanningResult) => {
    preparationPlan.value = result
  }

  const clearAll = () => {
    capabilityMapping.value = null
    mockInterview.value = null
    preparationPlan.value = null
  }

  return {
    capabilityMapping,
    mockInterview,
    preparationPlan,
    isAnalyzing,
    setCapabilityMapping,
    setMockInterview,
    setPreparationPlan,
    clearAll
  }
})

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isAuthenticated = computed(() => !!token.value)

  const setUser = (userData: User) => {
    user.value = userData
  }

  const setToken = (newToken: string) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const logout = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
  }

  return {
    user,
    token,
    isAuthenticated,
    setUser,
    setToken,
    logout
  }
})

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const loading = ref(false)
  const theme = ref<'light' | 'dark'>('light')

  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  const setLoading = (value: boolean) => {
    loading.value = value
  }

  const toggleTheme = () => {
    theme.value = theme.value === 'light' ? 'dark' : 'light'
  }

  return {
    sidebarCollapsed,
    loading,
    theme,
    toggleSidebar,
    setLoading,
    toggleTheme
  }
})
