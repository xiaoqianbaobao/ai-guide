<script setup lang="ts">
import { ref } from 'vue'
import JourneyNotebook from './JourneyNotebook.vue'
import { ideaToCustomerPrompts, ideaToCustomerStages } from '../utils/ideaToCustomerJourney'

const activeStage = ref(0)
</script>

<template>
  <JourneyNotebook
    v-model:active-stage="activeStage"
    :stages="ideaToCustomerStages"
    :prompts="ideaToCustomerPrompts"
  />
</template>
