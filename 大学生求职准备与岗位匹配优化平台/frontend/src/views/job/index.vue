<template>
  <div class="job-page">
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>岗位分析</span>
            </div>
          </template>

          <el-form :model="jdForm" label-width="100px">
            <el-form-item label="岗位JD">
              <el-input
                v-model="jdForm.jdText"
                type="textarea"
                :rows="10"
                placeholder="请粘贴岗位JD内容"
              />
            </el-form-item>

            <el-form-item label="公司信息">
              <el-input
                v-model="jdForm.companyInfo"
                placeholder="可选：公司名称和简介"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="analyzeJob" :loading="isAnalyzing">
                <el-icon v-if="!isAnalyzing"><Search /></el-icon>
                开始分析
              </el-button>
              <el-button @click="resetForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="mt-20" v-if="analysisResult">
          <template #header>
            <span>分析结果</span>
          </template>

          <el-descriptions :column="2" border class="result-descriptions">
            <el-descriptions-item label="公司">
              {{ analysisResult.company }}
            </el-descriptions-item>
            <el-descriptions-item label="岗位">
              {{ analysisResult.position }}
            </el-descriptions-item>
            <el-descriptions-item label="地点">
              {{ analysisResult.location }}
            </el-descriptions-item>
            <el-descriptions-item label="薪资">
              {{ analysisResult.salary_range }}
            </el-descriptions-item>
            <el-descriptions-item label="岗位类型">
              <el-tag>{{ analysisResult.job_type }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="能力匹配度">
              <el-progress
                :percentage="matchScore"
                :color="matchScoreColor"
              />
            </el-descriptions-item>
          </el-descriptions>

          <div class="ability-dimension mt-20">
            <h4>能力维度权重</h4>
            <div class="ability-bars">
              <div class="ability-bar">
                <span>技术深度</span>
                <el-progress :percentage="analysisResult.ability_dimension.technical_depth * 100" />
              </div>
              <div class="ability-bar">
                <span>实践经验</span>
                <el-progress :percentage="analysisResult.ability_dimension.practical_experience * 100" />
              </div>
              <div class="ability-bar">
                <span>沟通能力</span>
                <el-progress :percentage="analysisResult.ability_dimension.communication * 100" />
              </div>
              <div class="ability-bar">
                <span>领导力</span>
                <el-progress :percentage="analysisResult.ability_dimension.leadership * 100" />
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <span>核心要求</span>
          </template>
          <div class="requirements-list">
            <div
              v-for="req in analysisResult?.core_requirements || []"
              :key="req.skill"
              class="requirement-item"
            >
              <div class="req-header">
                <span class="req-skill">{{ req.skill }}</span>
                <el-tag
                  :type="req.importance === 'high' ? 'danger' : req.importance === 'medium' ? 'warning' : 'info'"
                  size="small"
                >
                  {{ req.importance === 'high' ? '必选项' : req.importance === 'medium' ? '重要' : '加分' }}
                </el-tag>
              </div>
              <p class="req-evidence">{{ req.evidence }}</p>
            </div>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>面试重点</span>
          </template>
          <el-tag
            v-for="focus in analysisResult?.interview_focus || []"
            :key="focus"
            class="focus-tag"
            type="success"
          >
            {{ focus }}
          </el-tag>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>收藏的岗位</span>
          </template>
          <div class="saved-jobs">
            <div
              v-for="job in savedJobs"
              :key="job.id"
              class="job-item"
              @click="loadJob(job)"
            >
              <div class="job-info">
                <h4>{{ job.company }}</h4>
                <p>{{ job.position }}</p>
              </div>
              <el-tag :type="job.matchScore >= 70 ? 'success' : 'warning'" size="small">
                {{ job.matchScore }}%
              </el-tag>
            </div>
            <el-empty v-if="savedJobs.length === 0" description="暂无收藏" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import type { JobAnalysisResult } from '@/types'
import { jobAnalysisApi } from '@/api/modules/job'

const jdForm = ref({
  jdText: '',
  companyInfo: ''
})

const isAnalyzing = ref(false)
const analysisResult = ref<JobAnalysisResult | null>(null)
const savedJobs = ref<Array<{ id: string; company: string; position: string; matchScore: number }>>([
  { id: '1', company: '字节跳动', position: '后端开发工程师', matchScore: 78 },
  { id: '2', company: '腾讯', position: '后台开发', matchScore: 65 },
  { id: '3', company: '阿里巴巴', position: 'Java开发', matchScore: 82 }
])

const matchScore = computed(() => {
  if (!analysisResult.value) return 0
  return Math.round(Math.random() * 30 + 60)
})

const matchScoreColor = computed(() => {
  if (matchScore.value >= 80) return '#67c23a'
  if (matchScore.value >= 60) return '#e6a23c'
  return '#f56c6c'
})

const analyzeJob = async () => {
  if (!jdForm.value.jdText) {
    ElMessage.warning('请输入岗位JD')
    return
  }

  isAnalyzing.value = true

  try {
    const response = await jobAnalysisApi.analyze({
      jd_text: jdForm.value.jdText,
      company_info: jdForm.value.companyInfo || undefined
    })

    if (response.data) {
      analysisResult.value = response.data
      ElMessage.success('岗位分析完成')
    }
  } catch (error) {
    ElMessage.error('岗位分析失败')
  } finally {
    isAnalyzing.value = false
  }
}

const resetForm = () => {
  jdForm.value = {
    jdText: '',
    companyInfo: ''
  }
  analysisResult.value = null
}

const loadJob = (job: any) => {
  console.log('Load job:', job)
}
</script>

<style scoped lang="scss">
.job-page {
  .card-header {
    font-weight: 600;
    font-size: 16px;
  }

  .result-descriptions {
    margin-bottom: 0;
  }

  .ability-dimension {
    h4 {
      margin: 0 0 16px;
      font-size: 14px;
      color: #606266;
    }

    .ability-bars {
      .ability-bar {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 16px;

        span {
          width: 80px;
          font-size: 14px;
          color: #606266;
        }

        .el-progress {
          flex: 1;
        }
      }
    }
  }

  .requirements-list {
    .requirement-item {
      margin-bottom: 16px;
      padding-bottom: 16px;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
        margin-bottom: 0;
        padding-bottom: 0;
      }

      .req-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;

        .req-skill {
          font-weight: 600;
          font-size: 14px;
          color: #303133;
        }
      }

      .req-evidence {
        margin: 0;
        font-size: 13px;
        color: #909399;
      }
    }
  }

  .focus-tag {
    margin-right: 8px;
    margin-bottom: 8px;
  }

  .saved-jobs {
    .job-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px;
      background-color: #f5f7fa;
      border-radius: 8px;
      margin-bottom: 12px;
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        background-color: #ecf5ff;
      }

      .job-info {
        h4 {
          margin: 0 0 4px;
          font-size: 14px;
          color: #303133;
        }

        p {
          margin: 0;
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }

  .mt-20 {
    margin-top: 20px;
  }
}
</style>
