<template>
  <div class="interview-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>面试准备</span>
          <el-button type="primary" @click="showGenerateDialog = true">
            <el-icon><MagicStick /></el-icon>
            生成题库
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="技术问题" name="technical">
          <div class="question-list">
            <el-card
              v-for="(q, index) in technicalQuestions"
              :key="index"
              class="question-card"
              shadow="hover"
            >
              <template #header>
                <div class="question-header">
                  <span class="question-text">{{ q.question }}</span>
                  <el-tag
                    :type="q.difficulty === 'easy' ? 'success' : q.difficulty === 'medium' ? 'warning' : 'danger'"
                    size="small"
                  >
                    {{ q.difficulty === 'easy' ? '简单' : q.difficulty === 'medium' ? '中等' : '困难' }}
                  </el-tag>
                </div>
              </template>

              <div class="question-content">
                <div class="follow-ups" v-if="q.follow_ups.length">
                  <h4>可能的追问：</h4>
                  <ul>
                    <li v-for="followUp in q.follow_ups" :key="followUp">{{ followUp }}</li>
                  </ul>
                </div>

                <div class="answer-framework">
                  <h4>答题框架：</h4>
                  <p>{{ q.good_answer_framework }}</p>
                </div>
              </div>

              <div class="question-actions">
                <el-button type="primary" size="small" @click="startPractice(q)">
                  开始练习
                </el-button>
                <el-button size="small" @click="markAsReviewed(q)">
                  {{ q.reviewed ? '已复习' : '标记复习' }}
                </el-button>
              </div>
            </el-card>

            <el-empty v-if="technicalQuestions.length === 0" description="暂无技术问题" />
          </div>
        </el-tab-pane>

        <el-tab-pane label="行为问题" name="behavioral">
          <div class="question-list">
            <el-card
              v-for="(q, index) in behavioralQuestions"
              :key="index"
              class="question-card"
              shadow="hover"
            >
              <template #header>
                <div class="question-header">
                  <span class="question-text">{{ q.question }}</span>
                  <el-tag type="info" size="small">{{ q.related_skill }}</el-tag>
                </div>
              </template>

              <div class="question-content">
                <div class="answer-guidance">
                  <h4>回答指导：</h4>
                  <p>{{ q.answer_guidance }}</p>
                </div>
              </div>

              <div class="question-actions">
                <el-button type="primary" size="small" @click="startPractice(q)">
                  开始练习
                </el-button>
              </div>
            </el-card>

            <el-empty v-if="behavioralQuestions.length === 0" description="暂无行为问题" />
          </div>
        </el-tab-pane>

        <el-tab-pane label="系统设计" name="system-design">
          <div class="question-list">
            <el-card
              v-for="(q, index) in systemDesignQuestions"
              :key="index"
              class="question-card"
              shadow="hover"
            >
              <template #header>
                <div class="question-header">
                  <span class="question-text">{{ q.question }}</span>
                  <el-tag
                    :type="q.difficulty === 'easy' ? 'success' : q.difficulty === 'medium' ? 'warning' : 'danger'"
                    size="small"
                  >
                    {{ q.difficulty === 'easy' ? '简单' : q.difficulty === 'medium' ? '中等' : '困难' }}
                  </el-tag>
                </div>
              </template>

              <div class="question-content">
                <div class="hints" v-if="q.hints.length">
                  <h4>提示：</h4>
                  <el-tag
                    v-for="hint in q.hints"
                    :key="hint"
                    size="small"
                    class="mr-8"
                  >
                    {{ hint }}
                  </el-tag>
                </div>
              </div>

              <div class="question-actions">
                <el-button type="primary" size="small" @click="startPractice(q)">
                  开始练习
                </el-button>
              </div>
            </el-card>

            <el-empty v-if="systemDesignQuestions.length === 0" description="暂无系统设计问题" />
          </div>
        </el-tab-pane>

        <el-tab-pane label="模拟面试" name="simulation">
          <div class="simulation-panel">
            <el-card>
              <template #header>
                <span>模拟面试设置</span>
              </template>

              <el-form :model="simulationForm" label-width="120px">
                <el-form-item label="面试时长">
                  <el-select v-model="simulationForm.duration">
                    <el-option label="15分钟" value="15" />
                    <el-option label="30分钟" value="30" />
                    <el-option label="45分钟" value="45" />
                    <el-option label="60分钟" value="60" />
                  </el-select>
                </el-form-item>

                <el-form-item label="题目类型">
                  <el-checkbox-group v-model="simulationForm.types">
                    <el-checkbox label="technical">技术问题</el-checkbox>
                    <el-checkbox label="behavioral">行为问题</el-checkbox>
                    <el-checkbox label="system-design">系统设计</el-checkbox>
                  </el-checkbox-group>
                </el-form-item>

                <el-form-item label="题目难度">
                  <el-radio-group v-model="simulationForm.difficulty">
                    <el-radio label="easy">简单</el-radio>
                    <el-radio label="medium">中等</el-radio>
                    <el-radio label="hard">困难</el-radio>
                  </el-radio-group>
                </el-form-item>

                <el-form-item>
                  <el-button type="primary" @click="startSimulation">
                    开始模拟面试
                  </el-button>
                </el-form-item>
              </el-form>
            </el-card>

            <el-card class="mt-20" v-if="simulationResult">
              <template #header>
                <span>模拟面试结果</span>
              </template>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="总题数">
                  {{ simulationResult.interview_simulation.question_count }}
                </el-descriptions-item>
                <el-descriptions-item label="预计时长">
                  {{ simulationResult.interview_simulation.estimated_duration }}
                </el-descriptions-item>
                <el-descriptions-item label="覆盖领域" :span="2">
                  {{ simulationResult.interview_simulation.coverage.join('、') }}
                </el-descriptions-item>
              </el-descriptions>
            </el-card>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="showGenerateDialog" title="生成面试题库" width="500px">
      <el-form :model="generateForm" label-width="100px">
        <el-form-item label="目标岗位">
          <el-select v-model="generateForm.targetPosition" placeholder="请选择目标岗位">
            <el-option label="字节跳动-后端开发" value="1" />
            <el-option label="腾讯-后台开发" value="2" />
            <el-option label="阿里巴巴-Java开发" value="3" />
          </el-select>
        </el-form-item>

        <el-form-item label="题目难度">
          <el-radio-group v-model="generateForm.difficulty">
            <el-radio label="easy">简单</el-radio>
            <el-radio label="medium">中等</el-radio>
            <el-radio label="hard">困难</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showGenerateDialog = false">取消</el-button>
        <el-button type="primary" @click="generateQuestions" :loading="isGenerating">
          生成
        </el-button>
      </template>
    </el-dialog>

    <el-drawer v-model="showPracticeDialog" title="答题练习" size="60%">
      <div class="practice-panel">
        <div class="question-area">
          <h3>{{ currentQuestion?.question }}</h3>
          <el-tag
            v-if="currentQuestion?.difficulty"
            :type="currentQuestion.difficulty === 'easy' ? 'success' : currentQuestion.difficulty === 'medium' ? 'warning' : 'danger'"
            size="small"
          >
            {{ currentQuestion.difficulty }}
          </el-tag>
        </div>

        <el-divider />

        <div class="answer-area">
          <h4>你的回答：</h4>
          <el-input
            v-model="practiceAnswer"
            type="textarea"
            :rows="8"
            placeholder="请在这里输入你的回答..."
          />
        </div>

        <div class="practice-actions">
          <el-button @click="showPracticeDialog = false">退出</el-button>
          <el-button type="primary" @click="submitAnswer">提交答案</el-button>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { MagicStick } from '@element-plus/icons-vue'
import type { TechnicalQuestion, BehavioralQuestion, SystemDesignQuestion, MockInterviewResult } from '@/types'
import { mockInterviewApi } from '@/api/modules/job'

const activeTab = ref('technical')
const showGenerateDialog = ref(false)
const showPracticeDialog = ref(false)
const isGenerating = ref(false)

const generateForm = ref({
  targetPosition: '',
  difficulty: 'medium'
})

const simulationForm = ref({
  duration: '30',
  types: ['technical'],
  difficulty: 'medium'
})

const simulationResult = ref<MockInterviewResult | null>(null)

const technicalQuestions = ref<TechnicalQuestion[]>([
  {
    question: '在你的二手交易平台项目中，如何解决高并发下的库存超卖问题？',
    difficulty: 'medium',
    follow_ups: [
      '除了你提到的方案，还有哪些可能的解决方案？',
      '如何测试你的解决方案的正确性？'
    ],
    good_answer_framework: '使用STAR法则，Situation描述项目背景，Task说明你的职责，Action详细讲解技术方案，Result量化成果'
  },
  {
    question: '请描述一下Redis的数据结构以及各自的使用场景',
    difficulty: 'medium',
    follow_ups: [
      '如何选择合适的数据结构？',
      'Redis的过期策略有哪些？'
    ],
    good_answer_framework: '列举常见数据结构（String、Hash、List、Set、ZSet），说明各自特点和适用场景'
  },
  {
    question: '如何设计一个高可用的分布式系统？',
    difficulty: 'hard',
    follow_ups: [
      '如何处理网络分区？',
      '如何保证数据一致性？'
    ],
    good_answer_framework: '从 CAP 理论出发，分析可用性和一致性的权衡，讨论常见的高可用架构方案'
  }
])

const behavioralQuestions = ref<BehavioralQuestion[]>([
  {
    question: '描述一次你在项目中遇到的技术难点，你是如何解决的？',
    related_skill: '问题解决',
    answer_guidance: '选择有挑战性的案例，突出你的思考过程和技术决策'
  },
  {
    question: '描述一次你与团队成员合作的经历，如何推动项目进展？',
    related_skill: '团队协作',
    answer_guidance: '使用STAR法则，强调沟通和协调能力'
  },
  {
    question: '如果你和上级在技术方案上有分歧，你会怎么处理？',
    related_skill: '沟通能力',
    answer_guidance: '展示专业性和成熟度，强调以数据和结果为导向'
  }
])

const systemDesignQuestions = ref<SystemDesignQuestion[]>([
  {
    question: '设计一个日活千万级的用户系统',
    difficulty: 'hard',
    hints: ['考虑扩展性、可用性', '数据库设计', '缓存策略', '负载均衡']
  },
  {
    question: '设计一个短链接服务',
    difficulty: 'medium',
    hints: ['链接生成算法', '存储方案', '跳转优化']
  },
  {
    question: '设计一个秒杀系统',
    difficulty: 'hard',
    hints: ['高并发处理', '库存扣减', '防刷策略']
  }
])

const currentQuestion = ref<any>(null)
const practiceAnswer = ref('')

const generateQuestions = async () => {
  isGenerating.value = true

  try {
    const response = await mockInterviewApi.generate({
      target_position: { position: '后端开发' } as any,
      resume_extraction: { structured_experiences: [] } as any,
      difficulty_preference: generateForm.value.difficulty as any
    })

    if (response.data) {
      technicalQuestions.value = response.data.question_bank?.technical || technicalQuestions.value
      behavioralQuestions.value = response.data.question_bank?.behavioral || behavioralQuestions.value
      systemDesignQuestions.value = response.data.question_bank?.system_design || systemDesignQuestions.value
      ElMessage.success('题库生成成功')
    }
  } catch (error) {
    ElMessage.error('题库生成失败')
  } finally {
    isGenerating.value = false
    showGenerateDialog.value = false
  }
}

const startSimulation = () => {
  simulationResult.value = {
    question_bank: {
      technical: technicalQuestions.value,
      behavioral: behavioralQuestions.value,
      system_design: systemDesignQuestions.value
    },
    interview_simulation: {
      estimated_duration: `${simulationForm.value.duration}分钟`,
      question_count: 8,
      coverage: simulationForm.value.types
    }
  }
  ElMessage.success('模拟面试已准备好')
}

const startPractice = (question: any) => {
  currentQuestion.value = question
  practiceAnswer.value = ''
  showPracticeDialog.value = true
}

const markAsReviewed = (question: any) => {
  question.reviewed = !question.reviewed
  ElMessage.success(question.reviewed ? '已标记为复习' : '已取消标记')
}

const submitAnswer = () => {
  if (!practiceAnswer.value.trim()) {
    ElMessage.warning('请输入你的回答')
    return
  }
  ElMessage.success('答案已提交')
  showPracticeDialog.value = false
}
</script>

<style scoped lang="scss">
.interview-page {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .question-list {
    .question-card {
      margin-bottom: 16px;

      .question-header {
        display: flex;
        justify-content: space-between;
        align-items: center;

        .question-text {
          font-size: 15px;
          font-weight: 500;
          color: #303133;
        }
      }

      .question-content {
        margin-bottom: 16px;

        h4 {
          margin: 0 0 8px;
          font-size: 14px;
          color: #606266;
        }

        ul {
          margin: 0;
          padding-left: 20px;
          color: #606266;
          font-size: 14px;

          li {
            margin-bottom: 4px;
          }
        }

        p {
          margin: 0;
          color: #606266;
          font-size: 14px;
        }
      }

      .question-actions {
        display: flex;
        gap: 8px;
      }
    }
  }

  .simulation-panel {
    max-width: 600px;
  }

  .practice-panel {
    .question-area {
      margin-bottom: 20px;

      h3 {
        margin: 0 0 12px;
        font-size: 18px;
        color: #303133;
      }
    }

    .answer-area {
      margin: 20px 0;

      h4 {
        margin: 0 0 12px;
        font-size: 14px;
        color: #606266;
      }
    }

    .practice-actions {
      display: flex;
      justify-content: flex-end;
      gap: 12px;
      margin-top: 20px;
    }
  }

  .mt-20 {
    margin-top: 20px;
  }

  .mr-8 {
    margin-right: 8px;
  }
}
</style>
