<template>
  <div class="resume-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>简历管理</span>
          <el-button type="primary" @click="showUploadDialog = true">
            <el-icon><Upload /></el-icon>
            上传简历
          </el-button>
        </div>
      </template>

      <div class="resume-tabs">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="我的简历" name="list">
            <div class="resume-list">
              <el-row :gutter="20">
                <el-col :span="8" v-for="resume in resumes" :key="resume.id">
                  <el-card class="resume-card" shadow="hover">
                    <div class="resume-card-header">
                      <el-icon size="40" color="#409eff"><Document /></el-icon>
                      <div class="resume-info">
                        <h3>{{ resume.name }}</h3>
                        <p>版本 {{ resume.version }} · {{ resume.updateTime }}</p>
                      </div>
                    </div>
                    <div class="resume-card-body">
                      <el-tag size="small" type="success">已完成解析</el-tag>
                      <el-tag size="small" type="warning">已优化</el-tag>
                    </div>
                    <div class="resume-card-footer">
                      <el-button text type="primary" @click="viewResume(resume)">查看</el-button>
                      <el-button text type="success" @click="optimizeResume(resume)">优化</el-button>
                      <el-button text type="danger" @click="deleteResume(resume)">删除</el-button>
                    </div>
                  </el-card>
                </el-col>
              </el-row>

              <el-empty v-if="resumes.length === 0" description="暂无简历" />
            </div>
          </el-tab-pane>

          <el-tab-pane label="简历分析" name="analysis">
            <div class="analysis-panel" v-if="currentAnalysis">
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-card>
                    <template #header>
                      <span>基本信息</span>
                    </template>
                    <el-descriptions :column="1" border>
                      <el-descriptions-item label="姓名">
                        {{ currentAnalysis.basic_info.name }}
                      </el-descriptions-item>
                      <el-descriptions-item label="教育背景">
                        {{ currentAnalysis.basic_info.education }}
                      </el-descriptions-item>
                      <el-descriptions-item label="核心技能">
                        <el-tag
                          v-for="skill in currentAnalysis.basic_info.skills"
                          :key="skill"
                          size="small"
                          class="mr-8"
                        >
                          {{ skill }}
                        </el-tag>
                      </el-descriptions-item>
                    </el-descriptions>
                  </el-card>
                </el-col>

                <el-col :span="12">
                  <el-card>
                    <template #header>
                      <span>技能矩阵</span>
                    </template>
                    <div class="skill-matrix">
                      <div class="skill-category" v-if="currentAnalysis.skill_matrix.programming_languages.length">
                        <h4>编程语言</h4>
                        <el-tag
                          v-for="skill in currentAnalysis.skill_matrix.programming_languages"
                          :key="skill"
                          class="mr-8"
                        >
                          {{ skill }}
                        </el-tag>
                      </div>
                      <div class="skill-category" v-if="currentAnalysis.skill_matrix.frameworks.length">
                        <h4>框架</h4>
                        <el-tag
                          v-for="skill in currentAnalysis.skill_matrix.frameworks"
                          :key="skill"
                          class="mr-8"
                        >
                          {{ skill }}
                        </el-tag>
                      </div>
                      <div class="skill-category" v-if="currentAnalysis.skill_matrix.databases.length">
                        <h4>数据库</h4>
                        <el-tag
                          v-for="skill in currentAnalysis.skill_matrix.databases"
                          :key="skill"
                          class="mr-8"
                        >
                          {{ skill }}
                        </el-tag>
                      </div>
                    </div>
                  </el-card>
                </el-col>
              </el-row>

              <el-card class="mt-20">
                <template #header>
                  <span>经历详情</span>
                </template>
                <el-timeline>
                  <el-timeline-item
                    v-for="exp in currentAnalysis.structured_experiences"
                    :key="exp.title"
                    :timestamp="exp.duration"
                    placement="top"
                  >
                    <el-card>
                      <h4>{{ exp.title }}</h4>
                      <p class="exp-role">{{ exp.organization }} · {{ exp.role }}</p>
                      <p class="exp-desc">{{ exp.description }}</p>
                      <div class="exp-achievements">
                        <el-tag
                          v-for="achievement in exp.key_achievements"
                          :key="achievement"
                          size="small"
                          type="success"
                          class="mr-8"
                        >
                          {{ achievement }}
                        </el-tag>
                      </div>
                    </el-card>
                  </el-timeline-item>
                </el-timeline>
              </el-card>

              <el-card class="mt-20" v-if="currentAnalysis.quantifiable_metrics.length">
                <template #header>
                  <span>可量化指标</span>
                </template>
                <div class="metrics-list">
                  <el-tag
                    v-for="metric in currentAnalysis.quantifiable_metrics"
                    :key="metric"
                    size="large"
                    class="mr-12"
                  >
                    {{ metric }}
                  </el-tag>
                </div>
              </el-card>
            </div>
            <el-empty v-else description="请先选择一个简历查看分析结果" />
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>

    <el-dialog v-model="showUploadDialog" title="上传简历" width="600px">
      <el-form :model="uploadForm" label-width="80px">
        <el-form-item label="简历名称">
          <el-input v-model="uploadForm.name" placeholder="请输入简历名称" />
        </el-form-item>
        <el-form-item label="简历内容">
          <el-input
            v-model="uploadForm.content"
            type="textarea"
            :rows="10"
            placeholder="请粘贴简历内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpload">上传</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showOptimizeDialog" title="简历优化" width="900px">
      <div class="optimize-panel" v-if="optimizationResult">
        <el-card>
          <template #header>
            <span>优化建议</span>
          </template>
          <div class="optimization-report">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="改动数量">
                {{ optimizationResult.optimization_report.changes_count }}
              </el-descriptions-item>
              <el-descriptions-item label="关键词覆盖率">
                {{ (optimizationResult.optimization_report.keyword_coverage * 100).toFixed(1) }}%
              </el-descriptions-item>
              <el-descriptions-item label="ATS评分">
                {{ optimizationResult.optimization_report.ats_score }}
              </el-descriptions-item>
              <el-descriptions-item label="改进维度">
                {{ optimizationResult.optimization_report.improved_dimensions.join('、') }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>优化后简历</span>
          </template>
          <div class="optimized-resume">
            <h4>个人简介</h4>
            <p>{{ optimizationResult.optimized_resume.summary }}</p>

            <h4 class="mt-20">经历描述</h4>
            <div
              v-for="(exp, index) in optimizationResult.optimized_resume.experience"
              :key="index"
              class="exp-comparison"
            >
              <div class="original">
                <el-tag type="info" size="small">原文</el-tag>
                <p>{{ exp.original }}</p>
              </div>
              <div class="optimized">
                <el-tag type="success" size="small">优化后</el-tag>
                <p>{{ exp.optimized }}</p>
              </div>
              <div class="changes">
                <el-tag
                  v-for="change in exp.changes"
                  :key="change"
                  size="small"
                  type="warning"
                  class="mr-8"
                >
                  {{ change }}
                </el-tag>
              </div>
            </div>
          </div>
        </el-card>
      </div>
      <div v-else-if="isOptimizing" class="loading-state">
        <el-icon class="is-loading" :size="32"><Loading /></el-icon>
        <p>正在优化简历，请稍候...</p>
      </div>
      <template #footer>
        <el-button @click="showOptimizeDialog = false">关闭</el-button>
        <el-button type="primary" @click="applyOptimization">应用优化</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, Document, Loading } from '@element-plus/icons-vue'
import type { ResumeExtractionResult, ResumeOptimizationResult } from '@/types'
import { resumeExtractionApi, resumeOptimizationApi } from '@/api/modules/job'

const activeTab = ref('list')
const showUploadDialog = ref(false)
const showOptimizeDialog = ref(false)
const isOptimizing = ref(false)

const uploadForm = ref({
  name: '',
  content: ''
})

const resumes = ref([
  { id: '1', name: '我的简历', version: 2, updateTime: '2024-01-15' },
  { id: '2', name: '技术岗简历', version: 1, updateTime: '2024-01-10' },
  { id: '3', name: '运营岗简历', version: 1, updateTime: '2024-01-05' }
])

const currentAnalysis = ref<ResumeExtractionResult | null>(null)
const optimizationResult = ref<ResumeOptimizationResult | null>(null)

const handleUpload = async () => {
  if (!uploadForm.value.content) {
    ElMessage.warning('请输入简历内容')
    return
  }

  try {
    const response = await resumeExtractionApi.extract({
      resume_text: uploadForm.value.content
    })

    if (response.data) {
      currentAnalysis.value = response.data
      resumes.value.push({
        id: Date.now().toString(),
        name: uploadForm.value.name || '新简历',
        version: 1,
        updateTime: new Date().toISOString().split('T')[0]
      })
      ElMessage.success('简历上传成功')
      showUploadDialog.value = false
      uploadForm.value = { name: '', content: '' }
      activeTab.value = 'list'
    }
  } catch (error) {
    ElMessage.error('简历解析失败')
  }
}

const viewResume = (resume: any) => {
  activeTab.value = 'analysis'
}

const optimizeResume = async (resume: any) => {
  showOptimizeDialog.value = true
  isOptimizing.value = true

  try {
    const response = await resumeOptimizationApi.optimize({
      resume_text: resume.content || '示例简历内容'
    })

    if (response.data) {
      optimizationResult.value = response.data
    }
  } catch (error) {
    ElMessage.error('简历优化失败')
  } finally {
    isOptimizing.value = false
  }
}

const deleteResume = (resume: any) => {
  ElMessageBox.confirm('确定要删除这份简历吗?', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    const index = resumes.value.findIndex(r => r.id === resume.id)
    if (index > -1) {
      resumes.value.splice(index, 1)
      ElMessage.success('删除成功')
    }
  })
}

const applyOptimization = () => {
  ElMessage.success('优化已应用')
  showOptimizeDialog.value = false
}

onMounted(() => {
  if (resumes.value.length > 0) {
    viewResume(resumes.value[0])
  }
})
</script>

<style scoped lang="scss">
.resume-page {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .resume-card {
    margin-bottom: 20px;

    .resume-card-header {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 16px;

      h3 {
        margin: 0 0 4px;
        font-size: 16px;
      }

      p {
        margin: 0;
        font-size: 12px;
        color: #909399;
      }
    }

    .resume-card-body {
      display: flex;
      gap: 8px;
      margin-bottom: 12px;
    }

    .resume-card-footer {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }
  }

  .skill-matrix {
    .skill-category {
      margin-bottom: 16px;

      h4 {
        margin: 0 0 8px;
        font-size: 14px;
        color: #606266;
      }
    }
  }

  .exp-role {
    color: #409eff;
    font-size: 14px;
    margin: 4px 0;
  }

  .exp-desc {
    color: #606266;
    font-size: 14px;
    margin: 8px 0;
  }

  .exp-achievements {
    margin-top: 8px;
  }

  .metrics-list {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .mr-8 {
    margin-right: 8px;
  }

  .mr-12 {
    margin-right: 12px;
  }

  .mt-20 {
    margin-top: 20px;
  }

  .optimize-panel {
    .exp-comparison {
      margin-bottom: 20px;
      padding: 16px;
      background-color: #f5f7fa;
      border-radius: 8px;

      .original, .optimized {
        margin: 12px 0;

        p {
          margin: 8px 0 0;
          color: #606266;
          font-size: 14px;
        }
      }

      .changes {
        margin-top: 8px;
      }
    }
  }

  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 0;

    p {
      margin-top: 16px;
      color: #909399;
    }
  }
}
</style>
