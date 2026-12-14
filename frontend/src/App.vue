<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import {
  ArrowUpRight,
  BookOpen,
  Files,
  History,
  LoaderCircle,
  RotateCcw,
  Send,
  SquarePen,
  Type,
  WandSparkles,
  X,
} from '@lucide/vue'
import { isOnline, sendText, sendDocuments, textActions, uploadUrl, type ApiResponse } from './api'
import DocumentInput from './components/DocumentInput.vue'
import ResponsePanel from './components/ResponsePanel.vue'

const online = ref<boolean>()
let timer: number
async function checkHealth() {
  online.value = await isOnline()
}
onMounted(() => {
  checkHealth()
  timer = window.setInterval(checkHealth, 30000)
})
onUnmounted(() => clearInterval(timer))

type Mode = 'text' | 'documents'
const mode = ref<Mode>('text')
const textUrl = ref(textActions[0].url)
const endpoint = computed(() => (mode.value === 'text' ? textUrl.value : uploadUrl))
const text = ref('')
const files = ref<File[]>([])
const busy = ref(false)
const error = ref('')
const result = ref<ApiResponse>()
const history = ref<{ title: string; response: ApiResponse }[]>([])
const dialog = ref<HTMLDialogElement>()
const ready = computed(() => (mode.value === 'text' ? !!text.value.trim() : files.value.length > 0))
const shortcut = /Mac/.test(navigator.platform) ? '⌘' : 'Ctrl'
const example =
  'Модель изучает язык на примерах. Чем разнообразнее примеры, тем лучше модель понимает контекст.'

function resetResponse() {
  result.value = undefined
  error.value = ''
}

function changeMode(next: Mode) {
  if (mode.value === next) return
  mode.value = next
  resetResponse()
}

function clear() {
  if (mode.value === 'text') text.value = ''
  else files.value = []
  resetResponse()
}

async function submit() {
  if (!ready.value || busy.value) return
  resetResponse()
  busy.value = true
  try {
    const isText = mode.value === 'text'
    const response = isText
      ? await sendText(textUrl.value, text.value)
      : await sendDocuments(files.value)
    result.value = response
    online.value = true
    const title = isText ? text.value : files.value.map((file) => file.name).join(', ')
    history.value.unshift({ title, response })
    if (history.value.length > 10) history.value.pop()
  } catch (err) {
    if (err instanceof TypeError) error.value = 'Не удалось подключиться к API.'
    else if (err instanceof DOMException) error.value = 'Сервер не ответил за 30 секунд.'
    else error.value = err instanceof Error ? err.message : 'Не удалось выполнить запрос.'
    checkHealth()
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <header>
    <div class="container row">
      <div class="brand"><img src="/logo.svg" alt="" width="35" height="35" />NLP Lab</div>
      <div class="tools">
        <span class="status" :class="{ online, offline: online === false }" role="status">
          {{ online === undefined ? 'Проверка API' : online ? 'API доступен' : 'API недоступен' }}
        </span>
        <a href="/docs" target="_blank" rel="noopener" aria-label="Документация API">
          <BookOpen /><span>Документация</span> API <ArrowUpRight :size="15" />
        </a>
      </div>
    </div>
  </header>

  <main class="container">
    <div class="row page-title">
      <h1>Песочница API</h1>
      <button class="history" @click="dialog?.showModal()"><History />История</button>
    </div>

    <div class="workspace">
      <form
        class="panel"
        @submit.prevent="submit"
        @keydown.ctrl.enter.prevent="submit"
        @keydown.meta.enter.prevent="submit"
      >
        <div class="row">
          <h2><SquarePen />Запрос</h2>
          <button type="button" :disabled="busy" @click="clear"><RotateCcw />Очистить</button>
        </div>
        <div class="tabs" role="group" aria-label="Тип запроса">
          <button
            type="button"
            :aria-pressed="mode === 'text'"
            :disabled="busy"
            @click="changeMode('text')"
          >
            <Type />Текст
          </button>
          <button
            type="button"
            :aria-pressed="mode === 'documents'"
            :disabled="busy"
            @click="changeMode('documents')"
          >
            <Files />Документы
          </button>
        </div>
        <select
          v-if="mode === 'text' && textActions.length > 1"
          v-model="textUrl"
          aria-label="Операция"
          :disabled="busy"
          @change="resetResponse"
        >
          <option v-for="action in textActions" :key="action.url" :value="action.url">
            {{ action.label }}
          </option>
        </select>
        <div v-if="mode === 'text'" class="editor">
          <textarea
            v-model="text"
            :disabled="busy"
            maxlength="10000"
            aria-label="Текст запроса"
            placeholder="Введите текст для анализа…"
          />
          <div class="row">
            <button v-if="!text" type="button" class="example" @click="text = example">
              <WandSparkles />Вставить пример
            </button>
            <span class="count">{{ text.length.toLocaleString('ru') }} / 10 000</span>
          </div>
        </div>
        <DocumentInput v-else v-model="files" :disabled="busy" />
        <button class="primary" :disabled="busy || !ready">
          <LoaderCircle v-if="busy" class="spin" /><Send v-else />
          {{ busy ? 'Отправка…' : 'Отправить' }}
          <kbd aria-hidden="true">{{ shortcut }} ↵</kbd>
        </button>
      </form>
      <ResponsePanel :endpoint="endpoint" :busy="busy" :error="error" :result="result" />
    </div>
  </main>

  <dialog ref="dialog" aria-labelledby="history-title">
    <div class="row">
      <h2 id="history-title"><History />История запросов</h2>
      <button aria-label="Закрыть" @click="dialog?.close()"><X /></button>
    </div>
    <p v-if="!history.length">Здесь появятся последние 10 успешных запросов до перезагрузки страницы.</p>
    <details v-for="(entry, index) in history" :key="index">
      <summary>{{ entry.title }}</summary>
      <pre>{{ entry.response.body }}</pre>
    </details>
    <button v-if="history.length" class="clear-history" @click="history = []">Очистить историю</button>
  </dialog>
</template>
