<template>
  <div class="history-page">
    <div class="page-header">
      <h1>测试历史记录</h1>
      <p>查看所有测试任务的历史记录和详细报告</p>
    </div>

    <div class="search-bar">
      <el-input 
        v-model="searchKeyword" 
        placeholder="搜索任务名称" 
        class="search-input"
        @input="handleSearch"
      />
      <el-button type="primary" @click="loadHistory">
        <el-icon name="Refresh" />
        刷新
      </el-button>
    </div>

    <el-card class="history-card">
      <el-table 
        :data="filteredRecords" 
        border 
        class="history-table"
        :loading="loading"
      >
        <el-table-column prop="task_name" label="任务名称" width="200" />
        <el-table-column prop="pipeline_name" label="流水线" width="120" />
        <el-table-column prop="response_time" label="响应时间" width="100">
          <template #default="scope">
            {{ scope.row.response_time ? scope.row.response_time.toFixed(2) + 's' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="success_rate" label="成功率" width="100">
          <template #default="scope">
            {{ scope.row.success_rate ? scope.row.success_rate.toFixed(1) + '%' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="ai_score" label="AI评分" width="100">
          <template #default="scope">
            <span 
              class="score-badge"
              :class="{ 
                high: scope.row.ai_score >= 7, 
                medium: scope.row.ai_score >= 4 && scope.row.ai_score < 7,
                low: scope.row.ai_score > 0 && scope.row.ai_score < 4
              }"
            >
              {{ scope.row.ai_score || '-' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="viewDetail(scope.row)">查看</el-button>
            <el-button size="small" type="danger" @click="deleteRecord(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        :current-page="currentPage"
        :page-sizes="[10, 20, 50]"
        :page-size="pageSize"
        layout="total, sizes, prev, pager, next, jumper"
        :total="total"
        class="pagination"
      />
    </el-card>

    <el-dialog title="测试详情" v-model="showDetailModal" width="900px">
      <div v-if="selectedRecord" class="detail-content">
        <div class="detail-header">
          <h3>{{ selectedRecord.task_name }}</h3>
          <div class="detail-meta">
            <span>创建时间: {{ selectedRecord.created_at }}</span>
            <span v-if="selectedRecord.pipeline_name">流水线: {{ selectedRecord.pipeline_name }}</span>
          </div>
        </div>

        <div class="detail-images">
          <div class="image-box">
            <div class="image-label">原图</div>
            <img 
              v-if="selectedRecord.original_image"
              :src="`data:image/png;base64,${selectedRecord.original_image}`" 
              alt="原图" 
              class="preview-image"
            />
            <div v-else class="no-image">无图片</div>
          </div>
          <div class="image-box">
            <div class="image-label">结果图</div>
            <img 
              v-if="selectedRecord.result_image"
              :src="`data:image/png;base64,${selectedRecord.result_image}`" 
              alt="结果图" 
              class="preview-image"
            />
            <div v-else class="no-image">无结果</div>
          </div>
        </div>

        <div class="detail-stats">
          <div class="stat-item">
            <span class="stat-label">响应时间</span>
            <span class="stat-value">{{ selectedRecord.response_time?.toFixed(2) || '-' }}s</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">成功率</span>
            <span class="stat-value">{{ selectedRecord.success_rate?.toFixed(1) || '-' }}%</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">AI评分</span>
            <span 
              class="stat-value score"
              :class="{ 
                high: selectedRecord.ai_score >= 7, 
                medium: selectedRecord.ai_score >= 4 && selectedRecord.ai_score < 7,
                low: selectedRecord.ai_score > 0 && selectedRecord.ai_score < 4
              }"
            >
              {{ selectedRecord.ai_score || '-' }}分
            </span>
          </div>
        </div>

        <div v-if="selectedRecord.assert_result" class="detail-assertions">
          <h4>五维度断言结果</h4>
          <div class="assertions-grid">
            <div 
              v-for="(assertion, index) in selectedRecord.assert_result.assertions" 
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
          <div class="assertion-summary" :class="{ pass: selectedRecord.assert_result.overall_pass }">
            {{ selectedRecord.assert_result.summary }}
          </div>
        </div>

        <div v-if="selectedRecord.ai_feedback" class="detail-feedback">
          <h4>AI评估反馈</h4>
          <p>{{ selectedRecord.ai_feedback }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const records = ref([])
const searchKeyword = ref('')
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const showDetailModal = ref(false)
const selectedRecord = ref(null)

const filteredRecords = computed(() => {
  if (!searchKeyword.value) return records.value
  return records.value.filter(r => 
    r.task_name.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

const loadHistory = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/history', {
      params: { page: currentPage.value, page_size: pageSize.value }
    })
    records.value = response.data.records
    total.value = response.data.total
  } catch (error) {
    console.error('加载历史记录失败:', error)
    alert('加载失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadHistory()
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadHistory()
}

const viewDetail = (record) => {
  selectedRecord.value = record
  showDetailModal.value = true
}

const deleteRecord = async (id) => {
  if (!confirm('确定删除该记录吗？')) return
  
  try {
    await axios.delete(`/api/history/${id}`)
    await loadHistory()
    alert('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.history-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 20px;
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

.search-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.search-input {
  flex: 1;
  max-width: 300px;
}

.history-card {
  border-radius: 12px;
}

.history-table {
  width: 100%;
}

.score-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.score-badge.high {
  background: #f6ffed;
  color: #52c41a;
}

.score-badge.medium {
  background: #fff7e6;
  color: #faad14;
}

.score-badge.low {
  background: #fff2f0;
  color: #ff4d4f;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}

.detail-content {
  padding: 16px;
}

.detail-header {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e8e8e8;
}

.detail-header h3 {
  font-size: 18px;
  margin-bottom: 8px;
}

.detail-meta {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #888;
}

.detail-images {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.image-box {
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
}

.image-label {
  padding: 8px 12px;
  background: #f5f7fa;
  font-size: 13px;
  font-weight: 500;
}

.preview-image {
  width: 100%;
  height: 300px;
  object-fit: contain;
  background: #fafafa;
}

.no-image {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fafafa;
  color: #999;
}

.detail-stats {
  display: flex;
  gap: 40px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.stat-item {
  display: flex;
  flex-direction: column;
}

.stat-label {
  font-size: 13px;
  color: #888;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #1a1a2e;
}

.stat-value.score.high {
  color: #52c41a;
}

.stat-value.score.medium {
  color: #faad14;
}

.stat-value.score.low {
  color: #ff4d4f;
}

.detail-assertions {
  margin-bottom: 20px;
}

.detail-assertions h4 {
  font-size: 16px;
  margin-bottom: 16px;
}

.assertions-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.assertion-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 12px;
  border-left: 3px solid #d9d9d9;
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
  font-size: 13px;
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

.assertion-summary {
  text-align: center;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
}

.assertion-summary.pass {
  background: #f6ffed;
  color: #52c41a;
}

.detail-feedback {
  padding: 16px;
  background: #f0f5ff;
  border-radius: 8px;
  border: 1px solid #91caff;
}

.detail-feedback h4 {
  font-size: 14px;
  margin-bottom: 8px;
  color: #1890ff;
}

.detail-feedback p {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
}
</style>