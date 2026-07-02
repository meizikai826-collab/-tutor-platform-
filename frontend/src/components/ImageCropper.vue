<template>
  <el-dialog
    v-model="visible"
    title="裁剪图片"
    width="600px"
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <div class="cropper-container">
      <cropper
        ref="cropperRef"
        :src="imageUrl"
        :stencil-props="{
          aspectRatio: 3 / 4,
          class: 'cropper-stencil'
        }"
        :canvas="true"
        :resize-image="{
          adjustStencil: false
        }"
        :move-image="{
          enabled: true
        }"
        :default-size="{
          type: 'cover',
          width: 450,
          height: 600
        }"
        class="cropper"
      />
    </div>

    <div class="cropper-info">
      <el-alert
        title="提示"
        type="info"
        :closable="false"
        show-icon
      >
        <template #default>
          <p>📐 裁剪比例：3:4（适合聊天记录和案例截图）</p>
          <p>💡 拖动选框调整位置，滚轮缩放大小</p>
        </template>
      </el-alert>
    </div>

    <template #footer>
      <div class="dialog-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" @click="handleCrop" :loading="cropping">
          确定裁剪
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { Cropper } from 'vue-advanced-cropper'
import 'vue-advanced-cropper/dist/style.css'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  imageUrl: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'crop'])

const visible = ref(props.modelValue)
const cropping = ref(false)
const cropperRef = ref(null)

watch(() => props.modelValue, (newVal) => {
  visible.value = newVal
})

watch(visible, (newVal) => {
  emit('update:modelValue', newVal)
})

const handleClose = () => {
  visible.value = false
}

const handleCrop = () => {
  if (!cropperRef.value) return

  cropping.value = true

  try {
    // 获取裁剪后的画布
    const canvas = cropperRef.value.getResult().canvas

    // 转换为 Blob
    canvas.toBlob((blob) => {
      if (!blob) {
        cropping.value = false
        return
      }

      // 创建 File 对象
      const file = new File([blob], 'cropped-image.jpg', { type: 'image/jpeg' })

      // 发送裁剪后的图片
      emit('crop', file)

      cropping.value = false
      visible.value = false
    }, 'image/jpeg', 0.9)
  } catch (error) {
    console.error('裁剪失败:', error)
    cropping.value = false
  }
}
</script>

<style scoped>
.cropper-container {
  width: 100%;
  height: 400px;
  background: #f5f5f5;
  border-radius: 8px;
  overflow: hidden;
}

.cropper {
  width: 100%;
  height: 100%;
}

.cropper-stencil {
  border: 2px solid #409eff;
}

.cropper-info {
  margin-top: 16px;
}

.cropper-info :deep(.el-alert__content) {
  line-height: 1.6;
}

.cropper-info :deep(.el-alert__content) p {
  margin: 4px 0;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>
