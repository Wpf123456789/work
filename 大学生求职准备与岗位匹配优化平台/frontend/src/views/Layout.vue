<template>
  <div class="layout-container">
    <el-container>
      <el-aside :width="isCollapsed ? '64px' : '240px'" class="sidebar">
        <div class="logo">
          <img src="@/assets/logo.png" alt="Logo" v-if="!isCollapsed" />
          <span v-if="!isCollapsed" class="logo-text">求职平台</span>
          <el-icon v-else size="24"><Promotion /></el-icon>
        </div>

        <el-menu
          :default-active="currentRoute"
          :collapse="isCollapsed"
          :collapse-transition="false"
          router
          class="sidebar-menu"
        >
          <el-menu-item index="/dashboard">
            <el-icon><House /></el-icon>
            <template #title>首页</template>
          </el-menu-item>

          <el-menu-item index="/resume">
            <el-icon><Document /></el-icon>
            <template #title>简历管理</template>
          </el-menu-item>

          <el-menu-item index="/job">
            <el-icon><Briefcase /></el-icon>
            <template #title>岗位分析</template>
          </el-menu-item>

          <el-menu-item index="/interview">
            <el-icon><ChatDotRound /></el-icon>
            <template #title>面试准备</template>
          </el-menu-item>

          <el-menu-item index="/plan">
            <el-icon><Calendar /></el-icon>
            <template #title>准备规划</template>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="header">
          <div class="header-left">
            <el-icon class="collapse-btn" @click="toggleSidebar">
              <Fold v-if="!isCollapsed" />
              <Expand v-else />
            </el-icon>
          </div>

          <div class="header-right">
            <el-button text @click="toggleTheme">
              <el-icon v-if="theme === 'light'"><Moon /></el-icon>
              <el-icon v-else><Sunny /></el-icon>
            </el-button>

            <el-dropdown @command="handleCommand">
              <span class="user-info">
                <el-avatar :size="32" src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png" />
                <span class="username">张同学</span>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">
                    <el-icon><User /></el-icon>个人中心
                  </el-dropdown-item>
                  <el-dropdown-item command="settings">
                    <el-icon><Setting /></el-icon>设置
                  </el-dropdown-item>
                  <el-dropdown-item command="logout" divided>
                    <el-icon><SwitchButton /></el-icon>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>

        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore, useUserStore } from '@/stores'
import {
  House,
  Document,
  Briefcase,
  ChatDotRound,
  Calendar,
  Promotion,
  Fold,
  Expand,
  Moon,
  Sunny,
  User,
  Setting,
  SwitchButton
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()

const isCollapsed = computed(() => appStore.sidebarCollapsed)
const theme = computed(() => appStore.theme)
const currentRoute = computed(() => route.path)

const toggleSidebar = () => {
  appStore.toggleSidebar()
}

const toggleTheme = () => {
  appStore.toggleTheme()
}

const handleCommand = (command: string) => {
  switch (command) {
    case 'logout':
      userStore.logout()
      router.push('/login')
      break
    case 'profile':
      break
    case 'settings':
      break
  }
}
</script>

<style scoped lang="scss">
.layout-container {
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  background-color: #304156;
  transition: width 0.3s;
  overflow: hidden;

  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 16px;
    background-color: #263445;

    img {
      width: 32px;
      height: 32px;
      margin-right: 8px;
    }

    .logo-text {
      color: #fff;
      font-size: 18px;
      font-weight: bold;
    }
  }

  .sidebar-menu {
    border-right: none;
    background-color: transparent;
  }
}

.header {
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;

  .header-left {
    display: flex;
    align-items: center;

    .collapse-btn {
      font-size: 20px;
      cursor: pointer;
      color: #606266;

      &:hover {
        color: #409eff;
      }
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;

    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;

      .username {
        font-size: 14px;
        color: #606266;
      }
    }
  }
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
}
</style>
