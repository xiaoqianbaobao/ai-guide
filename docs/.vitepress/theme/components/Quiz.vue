<script setup lang="ts">
import { ref, useId } from 'vue'

interface Option { id: string; text: string }
const props = defineProps<{ question: string; options: Option[]; correct: string; explanation?: string }>()
const groupName = `quiz-${useId()}`
const selected = ref('')
const submitted = ref(false)
function submit() { if (selected.value) submitted.value = true }
function reset() { selected.value = ''; submitted.value = false }
</script>

<template>
  <section class="quiz" aria-label="随堂自测">
    <span class="quiz-label">随堂自测 · 不记录成绩</span>
    <fieldset :disabled="submitted">
      <legend>{{ question }}</legend>
      <label v-for="option in options" :key="option.id" class="quiz-option" :class="{ selected: selected === option.id }">
        <input v-model="selected" type="radio" :name="groupName" :value="option.id">
        <span>{{ option.text }}</span>
      </label>
    </fieldset>
    <div v-if="submitted" class="quiz-result" role="status">
      <strong>{{ selected === props.correct ? '判断正确' : '再想一想' }}</strong>
      <p v-if="explanation">{{ explanation }}</p>
    </div>
    <button v-if="!submitted" type="button" class="quiz-action" :disabled="!selected" @click="submit">查看解析</button>
    <button v-else type="button" class="quiz-action" @click="reset">重新作答</button>
  </section>
</template>

<style scoped>
.quiz { margin:1.8em 0; padding:22px; border:1px solid var(--next-border); border-radius:10px; background:var(--next-bg); }
.quiz-label { display:block; margin-bottom:12px; color:var(--next-accent); font-size:13px; font-weight:700; }
fieldset { margin:0; padding:0; border:0; min-width:0; }
legend { padding:0; margin-bottom:14px; font-size:1.05em; font-weight:700; line-height:1.6; }
.quiz-option { display:flex; align-items:flex-start; gap:10px; margin:8px 0; padding:10px 12px; border:1px solid var(--next-border); border-radius:7px; background:var(--next-panel); cursor:pointer; line-height:1.65; }
.quiz-option.selected { border-color:var(--next-accent); }
.quiz-option:focus-within { outline:3px solid var(--next-accent); outline-offset:2px; }
.quiz-option input { flex:none; margin:6px 0 0; accent-color:var(--next-accent); }
.quiz-result { margin:16px 0; padding:12px 14px; border-left:3px solid var(--next-accent); background:var(--next-panel); line-height:1.7; }
.quiz-result p { margin:8px 0 0; }
.quiz-action { margin-top:12px; padding:8px 14px; border:1px solid var(--next-accent); border-radius:6px; color:var(--next-accent); font-weight:700; }
.quiz-action:disabled { opacity:.5; cursor:not-allowed; }
</style>
