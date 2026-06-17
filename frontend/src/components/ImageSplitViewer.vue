<template>
  <div class="split-viewer" ref="containerRef">
    <div class="image-container">
      <div class="image-wrapper left">
        <img :src="leftImage" alt="原图" class="split-image" />
        <div class="image-label">原图</div>
      </div>
      <div class="image-wrapper right">
        <img :src="rightImage" alt="结果图" class="split-image" />
        <div class="image-label">结果图</div>
      </div>
      <div 
        class="divider" 
        :style="{ left: dividerPosition + '%' }"
        @mousedown="startDrag"
      >
        <div class="divider-handle">
          <el-icon name="Move" class="handle-icon" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  leftImage: {
    type: String,
    required: true
  },
  rightImage: {
    type: String,
    required: true
  }
})

const containerRef = ref(null)
const dividerPosition = ref(50)
const isDragging = ref(false)

const startDrag = (e) => {
  isDragging.value = true
  document.addEventListener('mousemove', onDrag)
  document.addEventListener('mouseup', stopDrag)
}

const onDrag = (e) => {
  if (!isDragging.value || !containerRef.value) return
  
  const rect = containerRef.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const percentage = (x / rect.width) * 100
  
  dividerPosition.value = Math.max(10, Math.min(90, percentage))
}

const stopDrag = () => {
  isDragging.value = false
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
}

watch(() => [props.leftImage, props.rightImage], () => {
  dividerPosition.value = 50
})

onMounted(() => {})

onUnmounted(() => {
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
})
</script>

<style scoped>
.split-viewer {
  position: relative;
  width: 100%;
  height: 500px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  background: #1a1a2e;
}

.image-container {
  position: relative;
  width: 100%;
  height: 100%;
}

.image-wrapper {
  position: absolute;
  top: 0;
  height: 100%;
  overflow: hidden;
}

.image-wrapper.left {
  left: 0;
  width: 50%;
}

.image-wrapper.right {
  right: 0;
  width: 50%;
}

.split-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.image-label {
  position: absolute;
  top: 16px;
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  font-size: 14px;
  border-radius: 4px;
  z-index: 10;
}

.image-wrapper.left .image-label {
  left: 16px;
}

.image-wrapper.right .image-label {
  right: 16px;
}

.divider {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  background: #00d4ff;
  cursor: ew-resize;
  z-index: 20;
  transform: translateX(-50%);
}

.divider:hover {
  background: #7b2fff;
}

.divider-handle {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 40px;
  height: 40px;
  background: #00d4ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 10px rgba(0, 212, 255, 0.5);
}

.divider:hover .divider-handle {
  background: #7b2fff;
  box-shadow: 0 2px 10px rgba(123, 47, 255, 0.5);
}

.handle-icon {
  color: #fff;
  font-size: 18px;
}
</style>