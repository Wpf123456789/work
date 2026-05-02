export interface JobAnalysisResult {
  company: string
  position: string
  location: string
  salary_range: string
  job_type: string
  core_requirements: Requirement[]
  preferred_qualities: string[]
  responsibilities: string[]
  ability_dimension: AbilityDimension
  interview_focus: string[]
  summary: string
}

export interface Requirement {
  skill: string
  importance: 'high' | 'medium' | 'low'
  evidence: string
}

export interface AbilityDimension {
  technical_depth: number
  practical_experience: number
  communication: number
  leadership: number
}

export interface ResumeExtractionResult {
  basic_info: BasicInfo
  structured_experiences: StructuredExperience[]
  quantifiable_metrics: string[]
  skill_matrix: SkillMatrix
  capability_evidence: CapabilityEvidence
}

export interface BasicInfo {
  name: string
  education: string
  skills: string[]
}

export interface StructuredExperience {
  type: 'project' | 'internship' | 'competition' | 'research'
  title: string
  organization: string
  duration: string
  role: string
  description: string
  key_achievements: string[]
  technical_details: string[]
}

export interface SkillMatrix {
  programming_languages: string[]
  frameworks: string[]
  databases: string[]
  tools: string[]
  other_skills: string[]
}

export interface CapabilityEvidence {
  technical_depth: string[]
  problem_solving: string[]
  project_management: string[]
  communication: string[]
}

export interface CapabilityMappingResult {
  matching_analysis: MatchingAnalysis
  overall_match_score: number
  top_strengths: string[]
  top_improvements: string[]
}

export interface MatchingAnalysis {
  strong_match: CapabilityMatch[]
  weak_match: CapabilityMatch[]
  missing: CapabilityGap[]
}

export interface CapabilityMatch {
  capability: string
  job_requirement: string
  user_evidence: string
  match_score: number
}

export interface CapabilityGap {
  capability: string
  job_requirement: string
  gap_type: string
  learning_path: string
  improvement_suggestion?: string
}

export interface ResumeOptimizationResult {
  optimized_resume: OptimizedResume
  optimization_report: OptimizationReport
  versions: ResumeVersions
}

export interface OptimizedResume {
  summary: string
  experience: OptimizedSection[]
  education?: string
  skills?: string
}

export interface OptimizedSection {
  original: string
  optimized: string
  changes: string[]
}

export interface OptimizationReport {
  changes_count: number
  keyword_coverage: number
  ats_score: number
  improved_dimensions: string[]
}

export interface ResumeVersions {
  ats_friendly?: string
  visual_optimized?: string
  short_version?: string
}

export interface MockInterviewResult {
  question_bank: QuestionBank
  interview_simulation: InterviewSimulation
}

export interface QuestionBank {
  technical: TechnicalQuestion[]
  behavioral: BehavioralQuestion[]
  system_design: SystemDesignQuestion[]
}

export interface TechnicalQuestion {
  question: string
  difficulty: 'easy' | 'medium' | 'hard'
  follow_ups: string[]
  good_answer_framework: string
}

export interface BehavioralQuestion {
  question: string
  related_skill: string
  answer_guidance: string
}

export interface SystemDesignQuestion {
  question: string
  difficulty: 'easy' | 'medium' | 'hard'
  hints: string[]
}

export interface InterviewSimulation {
  estimated_duration: string
  question_count: number
  coverage: string[]
}

export interface PreparationPlanningResult {
  preparation_timeline: PreparationTimeline
  resource_recommendations: ResourceRecommendation[]
  daily_routine: DailyRoutine
  milestones: Milestones
}

export interface PreparationTimeline {
  week_1?: WeekPlan
  week_2?: WeekPlan
  week_3?: WeekPlan
  week_4?: WeekPlan
}

export interface WeekPlan {
  focus: string
  tasks: string[]
  estimated_hours: number
}

export interface ResourceRecommendation {
  skill: string
  resources: string[]
}

export interface DailyRoutine {
  morning: string
  afternoon: string
  evening: string
}

export interface Milestones {
  resume_optimized: string
  mock_interview_ready: string
  first_real_interview: string
}

export interface FullWorkflowResult {
  workflow: string
  steps: {
    job_analysis?: JobAnalysisResult
    resume_extraction?: ResumeExtractionResult
    capability_mapping?: CapabilityMappingResult
    resume_optimization?: ResumeOptimizationResult
    question_bank?: MockInterviewResult
    preparation_plan?: PreparationPlanningResult
  }
  final_result: {
    match_score?: number
    resume_optimized?: boolean
    question_count?: number
    top_strengths?: string[]
    top_improvements?: string[]
    milestones?: Milestones
  }
  next_steps?: string[]
}

export interface BaseResponse<T = any> {
  status: string
  message?: string
  data?: T
  timestamp: string
}

export interface User {
  id: string
  name: string
  email: string
  avatar?: string
  created_at: string
}

export interface Resume {
  id: string
  user_id: string
  version: number
  raw_text: string
  structured_data?: ResumeExtractionResult
  optimized_versions?: ResumeOptimizationResult[]
  created_at: string
  updated_at: string
}

export interface JobPosting {
  id: string
  source: string
  source_url: string
  company: string
  position: string
  location: string
  salary_range?: string
  raw_jd: string
  parsed_jd?: JobAnalysisResult
  created_at: string
}

export interface UserProfile {
  id: string
  user_id: string
  skills: SkillMatrix
  experiences: StructuredExperience[]
  capability_scores: Record<string, number>
  strengths: string[]
  weaknesses: string[]
  job_preferences: string[]
  last_updated: string
}
