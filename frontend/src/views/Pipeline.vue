<template>
  <div class="pipeline-page">
    <div class="page-header">
      <h1>测试流水线</h1>
      <p>配置多步骤测试流程，实现接口串联自动化测试</p>
    </div>

    <div class="pipeline-tabs">
      <el-tabs v-model="activeTab" class="tabs">
        <el-tab-pane label="运行流水线" name="run">
          <div class="run-section">
            <el-card>
              <div class="upload-area">
                <el-upload
                  class="upload-demo"
                  drag
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  accept="image/*"
                >
                  <el-icon name="Upload" class="upload-icon" />
                  <div class="el-upload__text">
                    <span>点击或拖拽上传图片</span>
                  </div>
                </el-upload>
              </div>
              
              <div class="steps-config">
                <div class="config-header">
                  <label class="steps-label">步骤库</label>
                  <span class="hint">点击添加到流水线</span>
                </div>
                <div class="steps-grid">
                  <div 
                    v-for="step in availableSteps" 
                    :key="step.type"
                    class="step-item"
                    :class="{ active: isStepInPipeline(step.type) }"
                    @click="addStep(step.type)"
                  >
                    <el-icon :size="24" :name="step.icon" />
                    <div class="step-info">
                      <span class="step-name">{{ step.name }}</span>
                      <span class="step-desc">{{ step.description }}</span>
                    </div>
                  </div>
                </div>
              </div>
              
              <div class="pipeline-canvas" v-if="pipelineSteps.length > 0">
                <div class="canvas-header">
                  <span class="canvas-title">当前流水线</span>
                  <el-button size="small" type="danger" @click="clearPipeline">清空</el-button>
                </div>
                <div class="steps-flow">
                  <div 
                    v-for="(step, index) in pipelineSteps" 
                    :key="index"
                    class="flow-node"
                    :class="{ active: selectedStepIndex === index }"
                    @click="selectStep(index)"
                  >
                    <div class="node-header">
                      <span class="node-index">{{ index + 1 }}</span>
                      <el-icon :size="20" :name="getStepInfo(step.type).icon" />
                      <span class="node-name">{{ getStepInfo(step.type).name }}</span>
                      <el-button 
                        size="mini" 
                        type="text" 
                        class="remove-btn"
                        @click.stop="removeStep(index)"
                      >
                        <el-icon name="Close" />
                      </el-button>
                    </div>
                    <div v-if="selectedStepIndex === index && getStepInfo(step.type).params" class="node-config" @click.stop>
                      <div class="config-header">参数配置</div>
                      <div class="config-content">
                        <div v-if="step.type === 'resize'" class="config-row">
                          <span class="config-label">宽度:</span>
                          <input type="number" v-model.number="step.params.width" min="1" max="2048" class="config-input" />
                          <span class="config-label">高度:</span>
                          <input type="number" v-model.number="step.params.height" min="1" max="2048" class="config-input" />
                        </div>
                        <div v-if="step.type === 'blur'" class="config-row">
                          <span class="config-label">模糊半径:</span>
                          <input type="range" v-model.number="step.params.radius" min="1" max="20" class="config-slider" />
                          <span class="config-value">{{ step.params.radius }}</span>
                        </div>
                        <div v-if="step.type === 'flip'" class="config-row">
                          <span class="config-label">方向:</span>
                          <select v-model="step.params.direction" class="config-select">
                            <option value="horizontal">水平翻转</option>
                            <option value="vertical">垂直翻转</option>
                          </select>
                        </div>
                        <div v-if="step.type === 'brightness'" class="config-row">
                          <span class="config-label">亮度:</span>
                          <input type="range" v-model.number="step.params.factor" min="0" max="3" step="0.1" class="config-slider" />
                          <span class="config-value">{{ step.params.factor.toFixed(1) }}</span>
                        </div>
                        <div v-if="step.type === 'contrast'" class="config-row">
                          <span class="config-label">对比度:</span>
                          <input type="range" v-model.number="step.params.factor" min="0" max="3" step="0.1" class="config-slider" />
                          <span class="config-value">{{ step.params.factor.toFixed(1) }}</span>
                        </div>
                      </div>
                    </div>
                    <div v-if="index < pipelineSteps.length - 1" class="flow-arrow-container">
                      <el-icon class="flow-arrow" name="ArrowRight" size="24" />
                    </div>
                  </div>
                </div>
              </div>
              
              <el-button 
                type="primary" 
                :disabled="!selectedFile || pipelineSteps.length === 0"
                @click="runPipeline"
                :loading="loading"
                class="run-btn"
              >
                <el-icon name="Play" />
                {{ loading ? '运行中...' : '运行流水线' }}
              </el-button>
            </el-card>

            <div v-if="result" class="result-section">
              <div class="result-header">
                <h3>执行结果</h3>
                <span :class="['status-badge', result.success ? 'success' : 'fail']">
                  {{ result.success ? '全部成功' : '执行失败' }}
                </span>
              </div>
              
              <div class="result-stats">
                <div class="stat-item">
                  <span class="stat-value">{{ result.step_count }}</span>
                  <span class="stat-label">总步骤</span>
                </div>
                <div class="stat-item">
                  <span class="stat-value">{{ result.completed_count }}</span>
                  <span class="stat-label">已完成</span>
                </div>
                <div class="stat-item">
                  <span class="stat-value">{{ result.total_time.toFixed(2) }}s</span>
                  <span class="stat-label">总耗时</span>
                </div>
                <div class="stat-item">
                  <span class="stat-value">{{ result.ai_score }}分</span>
                  <span class="stat-label">AI评分</span>
                </div>
              </div>
              
              <div class="steps-result">
                <h4>步骤执行详情</h4>
                <div class="steps-timeline">
                  <div 
                    v-for="(step, index) in result.steps" 
                    :key="index"
                    class="timeline-item"
                    :class="{ success: step.success, fail: !step.success }"
                  >
                    <div class="timeline-dot">
                      <el-icon :name="step.success ? 'Check' : 'Close'" />
                    </div>
                    <div class="timeline-content">
                      <div class="timeline-header">
                        <span class="step-name">{{ step.step_name }}</span>
                        <span class="step-time">{{ step.response_time.toFixed(2) }}s</span>
                      </div>
                      <div v-if="step.params" class="step-params">
                        参数: {{ JSON.stringify(step.params) }}
                      </div>
                      <div v-if="!step.success" class="step-error">
                        错误: {{ step.error }}
                      </div>
                      <div v-if="step.result_image" class="step-preview">
                        <img :src="'data:image/png;base64,' + step.result_image" alt="步骤结果" />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div class="final-preview">
                <h4>最终结果</h4>
                <div class="preview-images">
                  <div class="preview-item">
                    <span class="preview-label">原图</span>
                    <img :src="originalImageUrl" alt="原图" />
                  </div>
                  <div class="preview-item">
                    <span class="preview-label">结果</span>
                    <img v-if="result.final_image" :src="'data:image/png;base64,' + result.final_image" alt="结果" />
                  </div>
                </div>
              </div>
              
              <div class="execution-log">
                <h4>执行日志</h4>
                <el-scrollbar height="120px">
                  <div class="log-content">
                    <div v-for="(log, index) in result.execution_log" :key="index" class="log-item">
                      <span class="log-time">{{ index + 1 }}.</span>
                      <span>{{ log }}</span>
                    </div>
                  </div>
                </el-scrollbar>
              </div>
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="管理流水线" name="manage">
          <div class="manage-section">
            <div class="manage-header">
              <el-button type="primary" @click="showAddModal = true">
                <el-icon name="Plus" />
                添加流水线
              </el-button>
            </div>
            
            <el-table :data="pipelines" border class="pipelines-table">
              <el-table-column prop="name" label="名称" />
              <el-table-column prop="step_count" label="步骤数" />
              <el-table-column prop="steps" label="步骤" :formatter="formatSteps" />
              <el-table-column prop="created_at" label="创建时间" />
              <el-table-column label="操作">
                <template #default="scope">
                  <el-button size="small" @click="runSavedPipeline(scope.row)">运行</el-button>
                  <el-button size="small" type="danger" @click="deletePipeline(scope.row.id)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <el-dialog title="添加流水线" v-model="showAddModal" width="600px">
      <div class="modal-content">
        <el-form :model="newPipeline">
          <el-form-item label="流水线名称">
            <el-input v-model="newPipeline.name" placeholder="请输入名称" />
          </el-form-item>
          <el-form-item label="选择步骤">
            <div class="modal-steps-grid">
              <div 
                v-for="step in availableSteps" 
                :key="step.type"
                class="modal-step-item"
                :class="{ active: isStepInNewPipeline(step.type) }"
                @click="toggleNewPipelineStep(step.type)"
              >
                <el-icon :size="20" :name="step.icon" />
                <span>{{ step.name }}</span>
              </div>
            </div>
          </el-form-item>
          <el-form-item v-if="newPipeline.steps.length > 0" label="步骤顺序">
            <div class="steps-order-list">
              <div 
                v-for="(step, index) in newPipeline.steps" 
                :key="index"
                class="order-item"
              >
                <span class="order-num">{{ index + 1 }}</span>
                <span>{{ getStepInfo(step.type).name }}</span>
                <el-button size="mini" type="text" @click="removeNewPipelineStep(index)">
                  <el-icon name="Close" />
                </el-button>
              </div>
            </div>
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="showAddModal = false">取消</el-button>
        <el-button type="primary" @click="savePipeline">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const activeTab = ref('run')
const selectedFile = ref(null)
const pipelineSteps = ref([])
const selectedStepIndex = ref(-1)
const loading = ref(false)
const result = ref(null)
const pipelines = ref([])
const showAddModal = ref(false)
const newPipeline = ref({ name: '', steps: [] })
const availableSteps = ref([
  { type: 'seg', name: '服饰分割', description: '对图片进行服饰分割', icon: 'User' },
  { type: 'skin', name: '通用分割', description: '通用图像分割', icon: 'Palette' },
])

const originalImageUrl = computed(() => {
  if (!selectedFile.value) return ''
  return URL.createObjectURL(selectedFile.value)
})

const loadAvailableSteps = async () => {
  try {
    const response = await axios.get('/api/pipeline/steps')
    availableSteps.value = response.data
  } catch (error) {
    console.error('加载步骤失败:', error)
  }
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const getStepInfo = (stepType) => {
  const found = availableSteps.value.find(s => s.type === stepType)
  return found || { name: stepType, icon: 'Circle', description: '', params: null }
}

const isStepInPipeline = (stepType) => {
  return pipelineSteps.value.some(s => s.type === stepType)
}

const addStep = (stepType) => {
  const info = getStepInfo(stepType)
  pipelineSteps.value.push({
    type: stepType,
    params: info.params ? { ...info.params } : null
  })
}

const removeStep = (index) => {
  pipelineSteps.value.splice(index, 1)
  if (selectedStepIndex.value === index) {
    selectedStepIndex.value = -1
  } else if (selectedStepIndex.value > index) {
    selectedStepIndex.value--
  }
}

const selectStep = (index) => {
  selectedStepIndex.value = selectedStepIndex.value === index ? -1 : index
}

const clearPipeline = () => {
  pipelineSteps.value = []
  selectedStepIndex.value = -1
}

const runPipeline = async () => {
  if (!selectedFile.value || pipelineSteps.value.length === 0) return
  
  loading.value = true
  result.value = null
  
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('steps', JSON.stringify(pipelineSteps.value))
    
    const response = await axios.post('/api/pipeline/run', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    result.value = response.data
  } catch (error) {
    console.error('流水线运行失败:', error)
    alert('流水线运行失败')
  } finally {
    loading.value = false
  }
}

const loadPipelines = async () => {
  try {
    const response = await axios.get('/api/pipeline/list')
    pipelines.value = response.data
  } catch (error) {
    console.error('加载流水线失败:', error)
  }
}

const isStepInNewPipeline = (stepType) => {
  return newPipeline.value.steps.some(s => s.type === stepType)
}

const toggleNewPipelineStep = (stepType) => {
  const index = newPipeline.value.steps.findIndex(s => s.type === stepType)
  if (index > -1) {
    newPipeline.value.steps.splice(index, 1)
  } else {
    const info = getStepInfo(stepType)
    newPipeline.value.steps.push({
      type: stepType,
      params: info.params ? { ...info.params } : null
    })
  }
}

const removeNewPipelineStep = (index) => {
  newPipeline.value.steps.splice(index, 1)
}

const savePipeline = async () => {
  if (!newPipeline.value.name || newPipeline.value.steps.length === 0) {
    alert('请填写名称并选择步骤')
    return
  }
  
  try {
    await axios.post('/api/pipeline/save', {
      name: newPipeline.value.name,
      steps: JSON.stringify(newPipeline.value.steps)
    })
    
    showAddModal.value = false
    newPipeline.value = { name: '', steps: [] }
    await loadPipelines()
    alert('保存成功')
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败')
  }
}

const runSavedPipeline = async (pipeline) => {
  if (!selectedFile.value) {
    alert('请先上传图片')
    return
  }
  
  activeTab.value = 'run'
  pipelineSteps.value = JSON.parse(JSON.stringify(pipeline.steps))
  
  setTimeout(() => {
    runPipeline()
  }, 300)
}

const deletePipeline = async (id) => {
  if (!confirm('确定删除该流水线吗？')) return
  
  try {
    await axios.delete(`/api/pipeline/${id}`)
    await loadPipelines()
    alert('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

const formatSteps = (row) => {
  return row.steps.map(s => getStepInfo(typeof s === 'string' ? s : s.type).name).join(' → ')
}

onMounted(() => {
  loadAvailableSteps()
  loadPipelines()
})
</script>

<style scoped>
.pipeline-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 28px;
  color: #1a1a2e;
  margin-bottom: 8px;
}

.page-header p {
  color: #666;
  font-size: 14px;
}

.pipeline-tabs {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.tabs {
  --el-tabs-header-text-color: #666;
  --el-tabs-header-active-text-color: #00d4ff;
  --el-tabs-header-active-border-color: #00d4ff;
}

.run-section .el-card {
  margin-bottom: 24px;
}

.upload-area {
  margin-bottom: 24px;
}

.steps-config {
  margin-bottom: 24px;
}

.config-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.steps-label {
  font-weight: 600;
  font-size: 15px;
}

.hint {
  font-size: 12px;
  color: #999;
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: linear-gradient(145deg, #ffffff, #f8fafc);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  border: 2px solid #e2e8f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.step-item:hover {
  transform: translateY(-2px);
  background: linear-gradient(145deg, #f0f9ff, #faf5ff);
  border-color: #00d4ff;
  box-shadow: 0 8px 24px rgba(0, 212, 255, 0.15);
}

.step-item.active {
  background: linear-gradient(135deg, #00d4ff 0%, #7b2fff 100%);
  border-color: transparent;
  box-shadow: 0 8px 24px rgba(0, 212, 255, 0.3);
  transform: translateY(-2px);
}

.step-item.active .step-name,
.step-item.active .step-desc {
  color: #ffffff;
}

.step-item.active :deep(.el-icon) {
  color: #ffffff;
}

.step-info {
  display: flex;
  flex-direction: column;
}

.step-name {
  font-weight: 600;
  font-size: 14px;
}

.step-desc {
  font-size: 12px;
  color: #888;
  margin-top: 2px;
}

.pipeline-canvas {
  margin-bottom: 20px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 10px;
  border: 2px dashed #cbd5e1;
}

.canvas-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.canvas-title {
  font-weight: 600;
  color: #334155;
}

.steps-flow {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.flow-node {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 20px;
  background: linear-gradient(145deg, #ffffff, #fafbfc);
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  border: 2px solid #e8eef3;
  cursor: pointer;
}

.flow-node:hover {
  border-color: #c7d2fe;
  box-shadow: 0 6px 20px rgba(119, 140, 254, 0.12);
  transform: translateX(4px);
}

.flow-node.active {
  background: linear-gradient(145deg, #f0f9ff, #f5f3ff);
  border-color: #00d4ff;
  box-shadow: 0 8px 28px rgba(0, 212, 255, 0.18);
}

.node-header {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.node-index {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #00d4ff 0%, #7b2fff 100%);
  color: #fff;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 4px 10px rgba(0, 212, 255, 0.3);
  flex-shrink: 0;
}

.node-name {
  font-weight: 600;
  font-size: 15px;
  color: #1e293b;
}

.remove-btn {
  color: #94a3b8;
  margin-left: auto;
  padding: 8px;
  border-radius: 8px;
  transition: all 0.25s;
}

.remove-btn:hover {
  color: #ff4d4f;
  background: #fef2f2;
  transform: scale(1.1);
}

.node-config {
  width: 100%;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px dashed #cbd5e1;
}

.node-config .config-header {
  font-weight: 600;
  color: #475569;
  margin-bottom: 14px;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.node-config .config-header::before {
  content: '';
  width: 4px;
  height: 14px;
  background: linear-gradient(135deg, #00d4ff 0%, #7b2fff 100%);
  border-radius: 2px;
}

.node-config .config-content {
  padding: 16px;
  background: linear-gradient(145deg, #f8fafc, #f1f5f9);
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.node-config .config-row {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.node-config .config-label {
  font-size: 13px;
  color: #64748b;
  min-width: 65px;
  font-weight: 500;
}

.node-config .config-input {
  width: 110px;
  padding: 8px 14px;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  background: #ffffff;
  transition: all 0.25s;
}

.node-config .config-select {
  padding: 8px 14px;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  background: #ffffff;
  cursor: pointer;
  transition: all 0.25s;
  min-width: 120px;
}

.node-config .config-select:focus {
  outline: none;
  border-color: #00d4ff;
  box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.1);
}

.node-config .config-slider {
  flex: 1;
  min-width: 150px;
  max-width: 200px;
  height: 6px;
  cursor: pointer;
}

.node-config .config-value {
  font-size: 13px;
  color: #00d4ff;
  font-weight: 600;
  min-width: 40px;
  text-align: right;
}

.flow-arrow-container {
  display: flex;
  justify-content: center;
  padding: 8px 0;
}

.flow-arrow {
  color: #00d4ff;
}

.run-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
}

.result-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-header h3 {
  font-size: 18px;
  margin: 0;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
}

.status-badge.success {
  background: #f6ffed;
  color: #52c41a;
}

.status-badge.fail {
  background: #fff2f0;
  color: #ff4d4f;
}

.result-stats {
  display: flex;
  gap: 30px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 10px;
  margin-bottom: 24px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
}

.stat-label {
  font-size: 13px;
  color: #888;
  margin-top: 4px;
}

.steps-result h4 {
  font-size: 16px;
  margin-bottom: 16px;
}

.steps-timeline {
  margin-bottom: 24px;
}

.timeline-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 10px;
  margin-bottom: 12px;
  border-left: 4px solid transparent;
}

.timeline-item.success {
  border-left-color: #52c41a;
}

.timeline-item.fail {
  border-left-color: #ff4d4f;
}

.timeline-item:last-child {
  margin-bottom: 0;
}

.timeline-dot {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.timeline-item.success .timeline-dot {
  background: #f6ffed;
  color: #52c41a;
}

.timeline-item.fail .timeline-dot {
  background: #fff2f0;
  color: #ff4d4f;
}

.timeline-content {
  flex: 1;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.step-name {
  font-weight: 600;
}

.step-time {
  color: #888;
  font-size: 13px;
}

.step-params {
  font-size: 12px;
  color: #666;
  background: #fff;
  padding: 6px 10px;
  border-radius: 4px;
  margin-bottom: 8px;
}

.step-error {
  color: #ff4d4f;
  font-size: 13px;
}

.step-preview {
  margin-top: 12px;
}

.step-preview img {
  max-width: 200px;
  max-height: 200px;
  border-radius: 8px;
}

.final-preview {
  margin-bottom: 24px;
}

.final-preview h4 {
  font-size: 16px;
  margin-bottom: 16px;
}

.preview-images {
  display: flex;
  gap: 30px;
}

.preview-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.preview-label {
  font-size: 13px;
  color: #888;
}

.preview-item img {
  max-width: 300px;
  max-height: 300px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.execution-log {
  background: #1e293b;
  border-radius: 10px;
  padding: 16px;
}

.execution-log h4 {
  font-size: 14px;
  color: #e2e8f0;
  margin-bottom: 12px;
}

.log-content {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
}

.log-item {
  color: #94a3b8;
  padding: 4px 0;
}

.log-time {
  color: #64748b;
  margin-right: 8px;
}

.manage-section {
  margin-top: 20px;
}

.manage-header {
  margin-bottom: 20px;
}

.pipelines-table {
  width: 100%;
}

.modal-content {
  max-height: 400px;
  overflow-y: auto;
}

.modal-steps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 10px;
}

.modal-step-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.modal-step-item:hover {
  background: #e4e8ec;
}

.modal-step-item.active {
  background: linear-gradient(135deg, #00d4ff 0%, #7b2fff 100%);
  color: #fff;
}

.steps-order-list {
  background: #f8fafc;
  border-radius: 8px;
  padding: 12px;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: #fff;
  border-radius: 6px;
  margin-bottom: 8px;
}

.order-item:last-child {
  margin-bottom: 0;
}

.order-num {
  width: 22px;
  height: 22px;
  background: #00d4ff;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
</style>