<template>
  <div class="compare-page">
    <div class="page-header">
      <h1>图像对比</h1>
      <p>上传图片进行抠图测试，对比原图与抠图结果</p>
    </div>

    <div class="upload-section">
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
        <div class="el-upload__tip">支持 JPG、PNG 格式</div>
      </el-upload>
      
      <div class="segment-type">
        <span class="label">分割类型：</span>
        <el-radio-group v-model="segmentType" class="radio-group">
          <el-radio label="seg">服饰分割</el-radio>
          <el-radio label="skin">通用分割</el-radio>
        </el-radio-group>
      </div>
      
      <el-button 
        type="primary" 
        :disabled="!selectedFile"
        @click="runSegment"
        :loading="loading"
        class="run-btn"
      >
        <el-icon name="Play" />
        {{ loading ? '处理中...' : '开始抠图' }}
      </el-button>
    </div>

    <div v-if="result" class="result-section">
      <div class="split-viewer-wrapper">
        <ImageSplitViewer 
          :left-image="`data:image/png;base64,${result.original_image}`" 
          :right-image="`data:image/png;base64,${result.result_image}`" 
        />
      </div>

      <div class="info-grid">
        <div class="info-card">
          <div class="info-icon success">
            <el-icon><Zap /></el-icon>
          </div>
          <div class="info-content">
            <div class="info-label">响应时间</div>
            <div class="info-value">{{ result.response_time.toFixed(2) }}s</div>
          </div>
        </div>
        
        <div class="info-card">
          <div class="info-icon score">
            <el-icon><Star /></el-icon>
          </div>
          <div class="info-content">
            <div class="info-label">AI评分</div>
            <div class="info-value">{{ result.ai_score }}分</div>
          </div>
        </div>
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
            <div class="assertion-content">
              <div class="assertion-row">
                <span class="label">期望:</span>
                <span class="value">{{ assertion.expected }}</span>
              </div>
              <div class="assertion-row">
                <span class="label">实际:</span>
                <span class="value">{{ assertion.actual }}</span>
              </div>
              <div class="assertion-message">{{ assertion.message }}</div>
            </div>
          </div>
        </div>
        <div class="assertion-summary" :class="{ pass: result.assertions.overall_pass }">
          {{ result.assertions.summary }}
        </div>
      </div>

      <div v-if="result.ai_feedback" class="feedback-section">
        <h3>AI评估反馈</h3>
        <el-card class="feedback-card">
          {{ result.ai_feedback }}
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import ImageSplitViewer from '../components/ImageSplitViewer.vue'

const selectedFile = ref(null)
const segmentType = ref('seg')
const loading = ref(false)
const result = ref(null)

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const runSegment = async () => {
  if (!selectedFile.value) return
  
  loading.value = true
  result.value = null
  
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('segment_type', segmentType.value)
    
    const response = await axios.post('/api/segment', formData)
    
    result.value = response.data
  } catch (error) {
    console.error('分割失败:', error)
    console.error('错误详情:', error.response ? error.response.data : error.message)
    console.error('状态码:', error.response ? error.response.status : '无')
    result.value = null
    alert(`分割失败: ${error.response ? error.response.data.detail || error.response.data : error.message}`)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.compare-page {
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

.upload-section {
  background: #fff;
  border-radius: 12px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.upload-demo {
  margin-bottom: 20px;
}

.segment-type {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.segment-type .label {
  font-weight: 500;
  margin-right: 16px;
}

.radio-group {
  display: flex;
  gap: 20px;
}

.run-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
}

.result-section {
  background: #fff;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.split-viewer-wrapper {
  margin-bottom: 30px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.info-card {
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  border-radius: 12px;
  padding: 20px;
}

.info-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  color: #fff;
}

.info-icon.success {
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
}

.info-icon.score {
  background: linear-gradient(135deg, #faad14 0%, #d48806 100%);
}

.info-content {
  flex: 1;
}

.info-label {
  font-size: 13px;
  color: #888;
  margin-bottom: 4px;
}

.info-value {
  font-size: 24px;
  font-weight: 600;
  color: #1a1a2e;
}

.assertions-section {
  margin-bottom: 30px;
}

.assertions-section h3 {
  font-size: 18px;
  margin-bottom: 20px;
  color: #1a1a2e;
}

.assertions-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 20px;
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
  margin-bottom: 12px;
}

.assertion-name {
  font-weight: 600;
  font-size: 14px;
}

.check {
  color: #52c41a;
}

.cross {
  color: #ff4d4f;
}

.assertion-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 4px;
}

.assertion-row .label {
  color: #888;
}

.assertion-row .value {
  color: #333;
  font-weight: 500;
}

.assertion-message {
  font-size: 12px;
  color: #666;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed #e8e8e8;
}

.assertion-summary {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
}

.assertion-summary.pass {
  background: #f6ffed;
  color: #52c41a;
}

.feedback-section {
  margin-top: 20px;
}

.feedback-section h3 {
  font-size: 18px;
  margin-bottom: 16px;
  color: #1a1a2e;
}

.feedback-card {
  background: linear-gradient(135deg, #f0f5ff 0%, #e6f0ff 100%);
  border: 1px solid #91caff;
}
</style>