import { apiService } from './base'
import type {
  JobAnalysisResult,
  ResumeExtractionResult,
  CapabilityMappingResult,
  ResumeOptimizationResult,
  MockInterviewResult,
  PreparationPlanningResult,
  FullWorkflowResult
} from '@/types'

export interface JobAnalysisRequest {
  jd_text: string
  company_info?: string
  source_url?: string
}

export interface ResumeExtractionRequest {
  resume_text: string
  education_info?: string
}

export interface CapabilityMappingRequest {
  job_analysis_result: JobAnalysisResult
  resume_extraction_result: ResumeExtractionResult
}

export interface ResumeOptimizationRequest {
  resume_text: string
  target_position?: JobAnalysisResult
  capability_mapping?: CapabilityMappingResult
}

export interface MockInterviewRequest {
  target_position: JobAnalysisResult
  resume_extraction: ResumeExtractionResult
  capability_mapping?: CapabilityMappingResult
  difficulty_preference?: 'easy' | 'medium' | 'hard'
}

export interface PreparationPlanningRequest {
  capability_mapping: CapabilityMappingResult
  target_positions: JobAnalysisResult[]
  timeline?: number
  daily_available_hours?: number
}

export interface FullWorkflowRequest {
  jd_text: string
  resume_text: string
  company_info?: string
}

export const jobAnalysisApi = {
  analyze: (data: JobAnalysisRequest) => {
    return apiService.post<JobAnalysisResult>('/v1/job-analysis', data)
  }
}

export const resumeExtractionApi = {
  extract: (data: ResumeExtractionRequest) => {
    return apiService.post<ResumeExtractionResult>('/v1/resume-extraction', data)
  }
}

export const capabilityMappingApi = {
  map: (data: CapabilityMappingRequest) => {
    return apiService.post<CapabilityMappingResult>('/v1/capability-mapping', data)
  }
}

export const resumeOptimizationApi = {
  optimize: (data: ResumeOptimizationRequest) => {
    return apiService.post<ResumeOptimizationResult>('/v1/resume-optimization', data)
  }
}

export const mockInterviewApi = {
  generate: (data: MockInterviewRequest) => {
    return apiService.post<MockInterviewResult>('/v1/mock-interview', data)
  }
}

export const preparationPlanningApi = {
  createPlan: (data: PreparationPlanningRequest) => {
    return apiService.post<PreparationPlanningResult>('/v1/preparation-planning', data)
  }
}

export const workflowApi = {
  executeFullWorkflow: (data: FullWorkflowRequest) => {
    return apiService.post<FullWorkflowResult>('/v1/full-workflow', data)
  }
}
