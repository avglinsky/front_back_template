<script setup lang="ts">
import { ref, watch } from 'vue'
import { Braces, Check, CircleAlert, Copy, LoaderCircle, Timer } from '@lucide/vue'
import type { ApiResponse } from '../api'

const props = defineProps<{
  endpoint: string
  busy: boolean
  error: string
  result?: ApiResponse
}>()

const copyLabel = ref('Копировать')
watch(
  () => props.result,
  () => {
    copyLabel.value = 'Копировать'
  },
)

async function copy() {
  if (!props.result) return
  try {
    await navigator.clipboard.writeText(props.result.body)
    copyLabel.value = 'Скопировано'
  } catch {
    copyLabel.value = 'Не удалось скопировать'
  }
}
</script>

<template>
  <section class="panel">
    <div class="row">
      <h2><Braces />Ответ</h2>
      <button :disabled="!result" @click="copy">
        <Check v-if="copyLabel === 'Скопировано'" /><Copy v-else />{{ copyLabel }}
      </button>
    </div>
    <div class="output" aria-live="polite">
      <div v-if="busy" class="message"><LoaderCircle class="spin" :size="34" />Ждём ответа…</div>
      <div v-else-if="error" class="message" role="alert"><CircleAlert :size="32" />{{ error }}</div>
      <pre v-else-if="result">{{ result.body }}</pre>
      <div v-else class="message empty">
        <img src="/response.svg" width="180" alt="" />
        <strong>Здесь появится ответ</strong>
        <span>Отправьте запрос, чтобы увидеть результат</span>
      </div>
    </div>
    <div class="meta">
      <b>POST</b><code>{{ endpoint }}</code>
      <template v-if="result">
        <span class="metrics"
          ><span>{{ result.status }} OK</span><Timer :size="15" />{{ result.duration }} мс</span
        >
      </template>
    </div>
  </section>
</template>

<style scoped>
.output {
  display: grid;
  flex: 1;
  min-height: 300px;
  min-width: 0;
}
.message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 10px;
  font-size: 14px;
  line-height: 1.5;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.empty {
  position: relative;
  isolation: isolate;
  gap: 6px;
  padding-bottom: 18px;
  color: var(--muted);
}
.empty::before {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(#dcd8f6 1px, transparent 1px) center / 15px 15px;
  mask-image: radial-gradient(ellipse 52% 44% at 50% 39%, #000, transparent);
  z-index: -1;
}
.empty img {
  margin-bottom: 12px;
}
.empty strong {
  color: #42465d;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.35px;
}
.meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  border-top: 1px solid var(--border);
  padding-top: 18px;
  color: var(--muted);
  font-size: 12px;
}
.meta code {
  margin-right: auto;
  font-size: 13px;
}
.meta b {
  color: var(--accent);
  background: #f1eeff;
  padding: 4px 7px;
  border-radius: 6px;
  font-size: 11px;
}
.metrics {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.metrics span {
  color: #13825a;
}
pre {
  margin: 0;
  max-height: 440px;
}
</style>
