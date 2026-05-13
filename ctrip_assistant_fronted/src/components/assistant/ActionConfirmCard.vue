<script setup lang="ts">
defineProps<{
  content: string
  loading: boolean
}>()

const emit = defineEmits<{
  confirm: []
  revise: []
  cancel: []
}>()
</script>

<template>
  <div class="assistant-card assistant-confirm">
    <div class="assistant-card__header">
      <div>
        <h3>待确认操作</h3>
        <p class="assistant-card__subtext">以下操作即将提交执行，请确认是否继续。</p>
      </div>
      <el-tag type="warning">需要确认</el-tag>
    </div>
    <p class="assistant-confirm__text">{{ content }}</p>
    <div class="assistant-confirm__actions">
      <el-button type="primary" :loading="loading" @click="emit('confirm')">确认执行</el-button>
      <el-button @click="emit('revise')">我想修改</el-button>
      <el-button text @click="emit('cancel')">取消本次操作</el-button>
    </div>
  </div>
</template>
