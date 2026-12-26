<script setup lang="ts">
const filter = ref('')
const notes = ['环境安装与模型接入', '智能体与记忆', 'RAG 与重排序', '前端项目']
const shown = computed(() => notes.filter(title => title.includes(filter.value.trim())))
</script>

<template>
  <h1>课程实验目录</h1>
  <label>筛选章节 <input v-model="filter" type="search"></label>
  <ol v-if="shown.length">
    <li v-for="note in shown" :key="note">{{ note }}</li>
  </ol>
  <p v-else>没有匹配的章节。</p>
</template>
