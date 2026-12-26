<script setup lang="ts">
const show = ref(false)
</script>

<template>
  <h1>向量检索自查</h1>
  <p>余弦距离为 0.2 时，相似度是多少？</p>
  <button :aria-expanded="show" @click="show = !show">{{ show ? '收起' : '看答案' }}</button>
  <p v-if="show" class="answer">1 − 0.2 = 0.8。这个值不能当作回答正确的概率。</p>
</template>

<style scoped>
.answer { border-left: 3px solid teal; padding-left: 1rem; }
</style>
