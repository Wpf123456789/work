<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="24">
        <div class="welcome-card">
          <div class="welcome-content">
            <h1>欢迎回来，张同学！</h1>
            <p>距离你的目标岗位还差一步，继续加油 💪</p>
          </div>
          <div class="welcome-stats">
            <div class="stat-item">
              <span class="stat-value">{{ stats.resumeProgress }}%</span>
              <span class="stat-label">简历优化</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ stats.matchProgress }}%</span>
              <span class="stat-label">岗位匹配</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ stats.interviewProgress }}%</span>
              <span class="stat-label">面试准备</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="16">
        <el-card class="main-card">
          <template #header>
            <div class="card-header">
              <span>待完成任务</span>
            </div>
          </template>
          <el-checkbox-group v-model="selectedTasks">
            <el-checkbox
              v-for="task in tasks"
              :key="task.id"
              :label="task.id"
              class="task-item"
            >
              <div class="task-content">
                <span class="task-title">{{ task.title }}</span>
                <el-tag :type="task.type" size="small">{{ task.category }}</el-tag>
              </div>
            </el-checkbox>
          </el-checkbox-group>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <div class="card-header">
              <span>能力提升建议</span>
            </div>
          </template>
          <div class="suggestions">
            <el-row :gutter="12">
              <el-col :span="12" v-for="suggestion in suggestions" :key="suggestion.id">
                <div class="suggestion-card" @click="goToSuggestion(suggestion)">
                  <el-icon :size="24" :color="suggestion.color">
                    <component :is="suggestion.icon" />
                  </el-icon>
                  <div class="suggestion-info">
                    <h4>{{ suggestion.title }}</h4>
                    <p>{{ suggestion.description }}</p>
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近分析</span>
            </div>
          </template>
          <div class="recent-analyses">
            <div
              v-for="item in recentAnalyses"
              :key="item.id"
              class="analysis-item"
              @click="viewAnalysis(item)"
            >
              <el-icon size="20"><Document /></el-icon>
              <div class="analysis-info">
                <div class="analysis-title">{{ item.title }}</div>
                <div class="analysis-time">{{ item.time }}</div>
              </div>
              <el-tag :type="item.score >= 70 ? 'success' : 'warning'" size="small">
                {{ item.score }}%
              </el-tag>
            </div>
          </div>
        </el-card>

        <el-card class="mt-20">
          <template #header>
            <div class="card-header">
              <span>快捷入口</span>
            </div>
          </template>
          <div class="quick-actions">
            <el-button type="primary" plain @click="goToPage('/resume')">
              <el-icon><Upload /></el-icon>
              上传简历
            </el-button>
            <el-button type="success" plain @click="goToPage('/job')">
              <el-icon><Search /></el-icon>
              分析岗位
            </el-button>
            <el-button type="warning" plain @click="goToPage('/interview')">
              <el-icon><ChatDotRound /></el-icon>
              开始练习
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Upload, Search, ChatDotRound, Document, Trophy, TrendCharts, Reading, Promotion } from '@element-plus/icons-vue'

const router = useRouter()
const selectedTasks = ref<string[]>([])

const stats = ref({
  resumeProgress: 85,
  matchProgress: 72,
  interviewProgress: 60
})

const tasks = ref([
  { id: '1', title: '优化项目经历的量化表达', category: '简历', type: 'primary' },
  { id: '2', title: '准备系统设计面试', category: '面试', type: 'success' },
  { id: '3', title: '补充消息队列相关项目', category: '技能', type: 'warning' },
  { id: '4', title: '完善实习经历描述', category: '简历', type: 'primary' },
  { id: '5', title: '练习行为面试问题', category: '面试', type: 'success' }
])

const suggestions = ref([
  {
    id: 1,
    title: '分布式系统',
    description: '建议学习Kafka和微服务架构',
    icon: 'TrendCharts',
    color: '#409eff',
    path: '/plan'
  },
  {
    id: 2,
    title: '项目经验',
    description: '建议补充大型项目实战经验',
    icon: 'Trophy',
    color: '#67c23a',
    path: '/resume'
  },
  {
    id: 3,
    title: '算法能力',
    description: '每天完成2道算法题',
    icon: 'Reading',
    color: '#e6a23c',
    path: '/plan'
  },
  {
    id: 4,
    title: '沟通技巧',
    description: '练习STAR法则回答问题',
    icon: 'Promotion',
    color: '#f56c6c',
    path: '/interview'
  }
])

const recentAnalyses = ref([
  { id: 1, title: '字节跳动-后端开发', time: '2小时前', score: 78 },
  { id: 2, title: '腾讯-后台开发', time: '1天前', score: 65 },
  { id: 3, title: '阿里巴巴-Java开发', time: '3天前', score: 82 }
])

const goToPage = (path: string) => {
  router.push(path)
}

const goToSuggestion = (suggestion: any) => {
  router.push(suggestion.path)
}

const viewAnalysis = (item: any) => {
  console.log('View analysis:', item)
}
</script>

<style scoped lang="scss">
.dashboard {
  .welcome-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 8px;
    padding: 30px;
    color: #fff;
    display: flex;
    justify-content: space-between;
    align-items: center;

    h1 {
      font-size: 28px;
      margin-bottom: 8px;
    }

    p {
      font-size: 16px;
      opacity: 0.9;
    }

    .welcome-stats {
      display: flex;
      gap: 40px;

      .stat-item {
        text-align: center;

        .stat-value {
          display: block;
          font-size: 36px;
          font-weight: bold;
        }

        .stat-label {
          font-size: 14px;
          opacity: 0.8;
        }
      }
    }
  }

  .mt-20 {
    margin-top: 20px;
  }

  .card-header {
    font-weight: 600;
    font-size: 16px;
  }

  .main-card {
    .task-item {
      display: block;
      margin-bottom: 16px;

      .task-content {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-left: 8px;

        .task-title {
          font-size: 14px;
          color: #606266;
        }
      }
    }
  }

  .suggestions {
    .suggestion-card {
      background-color: #f5f7fa;
      padding: 16px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      display: flex;
      gap: 12px;
      margin-bottom: 12px;

      &:hover {
        background-color: #ecf5ff;
        transform: translateY(-2px);
      }

      .suggestion-info {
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

  .recent-analyses {
    .analysis-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px;
      border-bottom: 1px solid #f0f0f0;
      cursor: pointer;
      transition: background-color 0.3s;

      &:hover {
        background-color: #f5f7fa;
      }

      &:last-child {
        border-bottom: none;
      }

      .analysis-info {
        flex: 1;

        .analysis-title {
          font-size: 14px;
          color: #303133;
          margin-bottom: 4px;
        }

        .analysis-time {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }

  .quick-actions {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .el-button {
      width: 100%;
      justify-content: flex-start;
    }
  }
}
</style>
