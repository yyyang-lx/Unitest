<template>
  <div class="container">
    <el-container>
      <el-aside width="200px" class="sidebar">
        <div class="logo">
          <h2>UniTest</h2>
          <p>图像接口测试框架</p>
        </div>
        <el-menu :default-active="activeMenu" class="sidebar-menu">
          <el-menu-item index="compare" @click="navigate('compare')">
            <el-icon name="Image" />
            <span>图像对比</span>
          </el-menu-item>
          <el-menu-item index="batch" @click="navigate('batch')">
            <el-icon name="List" />
            <span>批量测试</span>
          </el-menu-item>
          <el-menu-item index="pipeline" @click="navigate('pipeline')">
            <el-icon name="GitBranch" />
            <span>流水线</span>
          </el-menu-item>
          <el-menu-item index="history" @click="navigate('history')">
            <el-icon name="History" />
            <span>测试历史</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main>
        <transition name="fade" mode="out-in">
          <Compare v-if="activeMenu === 'compare'" />
          <Batch v-else-if="activeMenu === 'batch'" />
          <Pipeline v-else-if="activeMenu === 'pipeline'" />
          <History v-else-if="activeMenu === 'history'" />
        </transition>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Compare from './views/Compare.vue'
import Batch from './views/Batch.vue'
import Pipeline from './views/Pipeline.vue'
import History from './views/History.vue'

const activeMenu = ref('compare')

const navigate = (menu) => {
  activeMenu.value = menu
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.container {
  height: 100vh;
  display: flex;
}

.sidebar {
  background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
  color: #fff;
}

.logo {
  padding: 20px;
  text-align: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo h2 {
  font-size: 24px;
  margin-bottom: 5px;
  background: linear-gradient(90deg, #00d4ff, #7b2fff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.logo p {
  font-size: 12px;
  color: #8892b0;
}

.sidebar-menu {
  border-right: none;
}

.sidebar-menu .el-menu-item {
  color: #ccd6f6;
  height: 48px;
  line-height: 48px;
}

.sidebar-menu .el-menu-item:hover {
  background: rgba(0, 212, 255, 0.1);
}

.sidebar-menu .el-menu-item.is-active {
  background: linear-gradient(90deg, rgba(0, 212, 255, 0.2), transparent);
  color: #00d4ff;
  border-right: 3px solid #00d4ff;
}

.el-main {
  padding: 20px;
  background: #f5f7fa;
  overflow-y: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>