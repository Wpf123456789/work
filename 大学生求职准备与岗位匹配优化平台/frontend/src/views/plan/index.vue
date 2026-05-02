<template>
  <div class="plan-page">
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card>
          <template #header>
            <span>学习计划</span>
          </template>

          <div class="timeline">
            <el-timeline>
              <el-timeline-item
                v-for="(week, key) in preparationTimeline"
                :key="key"
                :timestamp="`第${key.replace('week_', '')}周`"
                placement="top"
                :color="week.completed ? '#67c23a' : '#409eff'"
              >
                <el-card class="week-card" :class="{ completed: week.completed }">
                  <template #header>
                    <div class="week-header">
                      <h3>{{ week.focus }}</h3>
                      <el-tag size="small" :type="week.completed ? 'success' : 'primary'">
                        {{ week.completed ? '已完成' : '进行中' }}
                      </el-tag>
                    </div>
                  </template>

                  <div class="week-content">
                    <ul class="task-list">
                      <li v-for="task in week.tasks" :key="task">
                        <el-checkbox v-model="task.completed" @change="updateProgress">
                          <span :class="{ 'completed-text': task.completed }">{{ task.title }}</span>
                        </el-checkbox>
                      </li>
                    </ul>

                    <div class="week-stats">
                      <span>预计学习时长：{{ week.estimated_hours }}小时</span>
                      <span>已完成：{{ getCompletedCount(week) }}/{{ week.tasks.length }}</span>
                    </div>
                  </div>
                </el-card>
              </el-timeline-item>
            </el-timeline>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>里程碑</span>
          </template>

          <div class="milestones">
            <div class="milestone-item" v-for="(date, key) in milestones" :key="key">
              <div class="milestone-icon" :class="date.completed ? 'completed' : 'pending'">
                <el-icon v-if="date.completed"><Check /></el-icon>
                <span v-else>{{ date.days }}</span>
              </div>
              <div class="milestone-info">
                <h4>{{ date.title }}</h4>
                <p>{{ date.completed ? '已完成' : date.days + '天后' }}</p>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <span>每日安排</span>
          </template>

          <div class="daily-routine">
            <div class="routine-item">
              <div class="routine-time">上午</div>
              <div class="routine-content">
                <h4>{{ dailyRoutine.morning }}</h4>
              </div>
            </div>

            <el-divider />

            <div class="routine-item">
              <div class="routine-time">下午</div>
              <div class="routine-content">
                <h4>{{ dailyRoutine.afternoon }}</h4>
              </div>
            </div>

            <el-divider />

            <div class="routine-item">
              <div class="routine-time">晚上</div>
              <div class="routine-content">
                <h4>{{ dailyRoutine.evening }}</h4>
              </div>
            </div>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>学习资源推荐</span>
          </template>

          <div class="resources">
            <el-collapse>
              <el-collapse-item
                v-for="resource in resourceRecommendations"
                :key="resource.skill"
                :title="resource.skill"
              >
                <div class="resource-list">
                  <div
                    v-for="(item, index) in resource.resources"
                    :key="index"
                    class="resource-item"
                  >
                    <el-link :href="item.url" target="_blank" type="primary">
                      <el-icon><Document /></el-icon>
                      {{ item.title }}
                    </el-link>
                  </div>
                </div>
              </el-collapse-item>
            </el-collapse>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <span>整体进度</span>
          </template>

          <div class="overall-progress">
            <el-progress
              type="circle"
              :percentage="overallProgress"
              :color="progressColor"
            />
            <div class="progress-info">
              <p>简历优化：{{ progress.resume }}%</p>
              <p>面试准备：{{ progress.interview }}%</p>
              <p>技能提升：{{ progress.skill }}%</p>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Check, Document } from '@element-plus/icons-vue'
import type { PreparationTimelineResult } from '@/types'

const preparationTimeline = ref({
  week_1: {
    focus: '技术基础巩固',
    tasks: [
      { title: '复习操作系统和网络基础', completed: true },
      { title: '完成2道系统设计练习', completed: false },
      { title: '优化简历项目描述', completed: true }
    ],
    estimated_hours: 15,
    completed: false
  },
  week_2: {
    focus: '项目深度准备',
    tasks: [
      { title: '准备项目高频问题清单', completed: false },
      { title: '练习STAR法则回答', completed: false },
      { title: '补充分布式系统知识', completed: false }
    ],
    estimated_hours: 12,
    completed: false
  },
  week_3: {
    focus: '面试实战演练',
    tasks: [
      { title: '进行3次模拟面试', completed: false },
      { title: '复习算法和编程题', completed: false },
      { title: '准备行为面试问题', completed: false }
    ],
    estimated_hours: 14,
    completed: false
  },
  week_4: {
    focus: '综合提升',
    tasks: [
      { title: '查漏补缺', completed: false },
      { title: '调整心态和状态', completed: false },
      { title: '最后冲刺准备', completed: false }
    ],
    estimated_hours: 10,
    completed: false
  }
})

const milestones = ref([
  { title: '简历优化完成', days: 3, completed: false },
  { title: '模拟面试就绪', days: 7, completed: false },
  { title: '首次正式面试', days: 14, completed: false }
])

const dailyRoutine = ref({
  morning: '算法练习（LeetCode 2题）',
  afternoon: '项目深度准备 / 技术学习',
  evening: '岗位研究和公司调研'
})

const resourceRecommendations = ref([
  {
    skill: '分布式系统',
    resources: [
      { title: '《Designing Data-Intensive Applications》', url: '#' },
      { title: 'MIT 6.824 分布式系统课程', url: '#' },
      { title: 'Kafka官方文档', url: '#' }
    ]
  },
  {
    skill: '算法',
    resources: [
      { title: 'LeetCode算法题库', url: '#' },
      { title: '《剑指Offer》', url: '#' }
    ]
  },
  {
    skill: '系统设计',
    resources: [
      { title: '《系统设计面试》', url: '#' },
      { title: 'DDIA（英文版）', url: '#' }
    ]
  }
])

const progress = ref({
  resume: 85,
  interview: 60,
  skill: 45
})

const getCompletedCount = (week: any) => {
  return week.tasks.filter((t: any) => t.completed).length
}

const overallProgress = computed(() => {
  return Math.round((progress.value.resume + progress.value.interview + progress.value.skill) / 3)
})

const progressColor = computed(() => {
  if (overallProgress.value >= 80) return '#67c23a'
  if (overallProgress.value >= 60) return '#e6a23c'
  return '#f56c6c'
})

const updateProgress = () => {
  let totalTasks = 0
  let completedTasks = 0

  Object.values(preparationTimeline.value).forEach((week: any) => {
    totalTasks += week.tasks.length
    completedTasks += week.tasks.filter((t: any) => t.completed).length
  })

  const taskProgress = Math.round((completedTasks / totalTasks) * 100)
  progress.value.skill = taskProgress
}
</script>

<style scoped lang="scss">
.plan-page {
  .timeline {
    .week-card {
      .week-header {
        display: flex;
        justify-content: space-between;
        align-items: center;

        h3 {
          margin: 0;
          font-size: 16px;
          color: #303133;
        }
      }

      .week-content {
        .task-list {
          list-style: none;
          padding: 0;
          margin: 0;

          li {
            margin-bottom: 12px;

            .completed-text {
              text-decoration: line-through;
              color: #909399;
            }
          }
        }

        .week-stats {
          display: flex;
          justify-content: space-between;
          margin-top: 16px;
          padding-top: 12px;
          border-top: 1px solid #f0f0f0;
          font-size: 13px;
          color: #909399;
        }
      }

      &.completed {
        opacity: 0.7;
      }
    }
  }

  .milestones {
    .milestone-item {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 20px;

      &:last-child {
        margin-bottom: 0;
      }

      .milestone-icon {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        font-weight: bold;

        &.completed {
          background-color: #67c23a;
          color: #fff;
        }

        &.pending {
          background-color: #f0f2f5;
          color: #909399;
        }
      }

      .milestone-info {
        flex: 1;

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

  .daily-routine {
    .routine-item {
      display: flex;
      gap: 16px;

      .routine-time {
        width: 60px;
        font-weight: 600;
        color: #409eff;
        font-size: 14px;
      }

      .routine-content {
        flex: 1;

        h4 {
          margin: 0;
          font-size: 14px;
          color: #606266;
        }
      }
    }
  }

  .resources {
    .resource-list {
      .resource-item {
        margin-bottom: 8px;

        &:last-child {
          margin-bottom: 0;
        }
      }
    }
  }

  .overall-progress {
    display: flex;
    align-items: center;
    gap: 24px;

    .progress-info {
      flex: 1;

      p {
        margin: 0 0 8px;
        font-size: 14px;
        color: #606266;

        &:last-child {
          margin-bottom: 0;
        }
      }
    }
  }

  .mt-20 {
    margin-top: 20px;
  }
}
</style>
