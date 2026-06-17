<template>
  <div class="batch-page">
    <div class="page-header">
      <h1>批量测试</h1>
      <p>连续调用接口进行稳定性测试，验证接口可靠性</p>
    </div>

    <div class="config-section">
      <el-card class="config-card">
        <div class="config-row">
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
        
        <div class="config-row">
          <div class="config-item">
            <label>分割类型</label>
            <el-radio-group v-model="segmentType" class="radio-group">
              <el-radio label="seg">服饰分割</el-radio>
              <el-radio label="skin">通用分割</el-radio>
            </el-radio-group>
          </div>
          
          <div class="config-item">
            <label>测试次数</label>
            <el-input-number 
              v-model="repeatCount" 
              :min="1" 
              :max="50" 
              class="input-number"
            />
          </div>
        </div>
        
        <el-button 
          type="primary" 
          :disabled="!selectedFile"
          @click="runBatchTest"
          :loading="loading"
          class="run-btn"
        >
          <el-icon name="Play" />
          {{ loading ? '测试中...' : '开始批量测试' }}
        </el-button>
      </el-card>
    </div>

    <div v-if="result" class="result-section">
      <div class="summary-cards">
        <el-card class="summary-card success-card">
          <div class="card-icon">
            <el-icon name="CheckCircle" />
          </div>
          <div class="card-content">
            <div class="card-value">{{ result.success_count }}/{{ result.total_count }}</div>
            <div class="card-label">成功次数</div>
          </div>
        </el-card>
        
        <el-card class="summary-card rate-card">
          <div class="card-icon">
            <el-icon name="TrendingUp" />
          </div>
          <div class="card-content">
            <div class="card-value">{{ result.success_rate.toFixed(1) }}%</div>
            <div class="card-label">成功率</div>
          </div>
        </el-card>
        
        <el-card class="summary-card time-card">
          <div class="card-icon">
            <el-icon name="Clock" />
          </div>
          <div class="card-content">
            <div class="card-value">{{ result.avg_response_time.toFixed(2) }}s</div>
            <div class="card-label">平均响应时间</div>
          </div>
        </el-card>
      </div>

      <div class="charts-section">
        <el-card>
          <h3>测试结果趋势</h3>
          <div class="results-grid" :style="{ gridTemplateColumns: `repeat(${result.total_count}, 1fr)` }">
            <div 
              v-for="(item, index) in result.results" 
              :key="index"
              class="result-item"
              :class="{ success: item.success, fail: !item.success }"
            >
              <span class="result-index">{{ index + 1 }}</span>
              <span v-if="item.success" class="result-time">{{ item.response_time.toFixed(2) }}s</span>
              <span v-else class="result-error">失败</span>
            </div>
          </div>
        </el-card>
      </div>

      <div v-if="result.final_image" class="preview-section">
        <el-card>
          <h3>分割结果预览</h3>
          <div class="preview-container">
            <div class="preview-item">
              <span class="preview-label">原图</span>
              <img :src="previewOriginal" class="preview-image" />
            </div>
            <div class="preview-item">
              <span class="preview-label">分割结果</span>
              <img :src="`data:image/png;base64,${result.final_image}`" class="preview-image" />
            </div>
          </div>
        </el-card>
      </div>

      <div class="assertions-section">
        <h3>五维度断言结果</h3>
        <div class="assertions-grid">
          <div 
            v-for="(assertion, index) in result.assertions.assertions" 
            :key="index"
            class="assertion-card"
            :class="{ pass: assertion.pass, fail: !assertion.pass }"
          >
            <div class="assertion-header">
              <span class="assertion-name">{{ assertion.name }}</span>
              <el-icon :name="assertion.pass ? 'Check' : 'Close'" :class="assertion.pass ? 'check' : 'cross'" />
            </div>
            <div class="assertion-message">{{ assertion.message }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const selectedFile = ref(null)
const segmentType = ref('seg')
const repeatCount = ref(10)
const loading = ref(false)
const result = ref(null)
const previewOriginal = ref('')

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const runBatchTest = async () => {
  if (!selectedFile.value) return
  
  loading.value = true
  result.value = null
  
  try {
    const reader = new FileReader()
    reader.readAsDataURL(selectedFile.value)
    reader.onload = (e) => {
      previewOriginal.value = e.target.result
    }
    
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('segment_type', segmentType.value)
    formData.append('repeat_count', repeatCount.value)
    
    const response = await axios.post('/api/batch-test', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    result.value = response.data
  } catch (error) {
    console.error('批量测试失败:', error)
    alert('批量测试失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.batch-page {
  max-width: 1200px;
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

.config-section {
  margin-bottom: 30px;
}

.config-card {
  padding: 24px;
}

.config-row {
  margin-bottom: 20px;
}

.config-row:last-child {
  margin-bottom: 0;
}

.config-item {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.config-item label {
  font-weight: 500;
  min-width: 80px;
}

.input-number {
  width: 120px;
}

.run-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
}

.result-section {
  margin-top: 30px;
}

.summary-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.summary-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border-radius: 12px;
}

.success-card {
  background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%);
  border-color: #b7eb8f;
}

.rate-card {
  background: linear-gradient(135deg, #fff7e6 0%, #ffd591 100%);
  border-color: #ffc53d;
}

.time-card {
  background: linear-gradient(135deg, #e6f7ff 0%, #b3d9ff 100%);
  border-color: #73d1ff;
}

.card-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  color: #fff;
  font-size: 24px;
}

.success-card .card-icon {
  background: #52c41a;
}

.rate-card .card-icon {
  background: #faad14;
}

.time-card .card-icon {
  background: #1890ff;
}

.card-content {
  flex: 1;
}

.card-value {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a2e;
}

.card-label {
  font-size: 13px;
  color: #666;
}

.charts-section {
  margin-bottom: 30px;
}

.charts-section h3 {
  margin-bottom: 20px;
  font-size: 16px;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  gap: 8px;
}

.result-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px;
  border-radius: 8px;
  font-size: 12px;
}

.result-item.success {
  background: #f6ffed;
  border: 1px solid #b7eb8f;
}

.result-item.fail {
  background: #fff2f0;
  border: 1px solid #ffccc7;
}

.result-index {
  font-weight: 600;
  margin-bottom: 4px;
}

.result-time {
  color: #52c41a;
}

.result-error {
  color: #ff4d4f;
}

.assertions-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
}

.assertions-section h3 {
  font-size: 18px;
  margin-bottom: 20px;
}

.assertions-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
}

.assertion-card {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 16px;
  border-left: 4px solid #d9d9d9;
}

.assertion-card.pass {
  border-left-color: #52c41a;
  background: #f6ffed;
}

.assertion-card.fail {
  border-left-color: #ff4d4f;
  background: #fff2f0;
}

.assertion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.assertion-name {
  font-weight: 600;
}

.check {
  color: #52c41a;
}

.cross {
  color: #ff4d4f;
}

.assertion-message {
  font-size: 12px;
  color: #666;
}

.preview-section {
  margin-bottom: 30px;
}

.preview-section h3 {
  margin-bottom: 20px;
  font-size: 16px;
}

.preview-container {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.preview-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview-label {
  margin-bottom: 12px;
  font-weight: 500;
}

.preview-image {
  max-width: 300px;
  max-height: 300px;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
}
</style>