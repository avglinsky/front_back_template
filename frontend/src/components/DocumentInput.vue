<script setup lang="ts">
import { ref, watch } from 'vue'
import { CloudUpload, FileText, X } from '@lucide/vue'

const files = defineModel<File[]>({ required: true })
const props = defineProps<{ disabled: boolean }>()
const picker = ref<HTMLInputElement>()
const dragging = ref(false)
const error = ref('')
const accept = '.txt,.md,.pdf,.docx'
watch(files, () => {
  error.value = ''
})

function add(list?: FileList | null) {
  dragging.value = false
  if (props.disabled || !list?.length) return
  const next = [...files.value, ...list]
  if (next.length > 5) error.value = 'Можно выбрать до 5 файлов.'
  else if (next.some((f) => !accept.split(',').some((ext) => f.name.toLowerCase().endsWith(ext))))
    error.value = 'Выберите файлы TXT, MD, PDF или DOCX.'
  else if (next.some((f) => !f.size || f.size > 10 * 1024 * 1024))
    error.value = 'Нужны непустые файлы до 10 МБ каждый.'
  else files.value = next
  if (picker.value) picker.value.value = ''
}
</script>

<template>
  <div class="documents">
    <input ref="picker" type="file" hidden multiple :accept="accept" @change="add(picker?.files)" />
    <button
      type="button"
      class="drop"
      :class="{ dragging }"
      :disabled="disabled"
      @click="picker?.click()"
      @dragover.prevent="dragging = true"
      @dragleave="dragging = false"
      @drop.prevent="add($event.dataTransfer?.files)"
    >
      <CloudUpload :size="32" />
      <strong>Перетащите файлы или <span>выберите</span></strong>
      TXT, MD, PDF, DOCX · до 5 файлов по 10 МБ
    </button>
    <small v-if="error" role="alert">{{ error }}</small>
    <div v-for="(file, index) in files" :key="index" class="file">
      <FileText /><span>{{ file.name }}</span>
      <small>{{ Math.ceil(file.size / 1024) }} КБ</small>
      <button
        type="button"
        :aria-label="'Убрать ' + file.name"
        :disabled="disabled"
        @click="files = files.filter((_, i) => i !== index)"
      >
        <X />
      </button>
    </div>
  </div>
</template>

<style scoped>
.documents {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.drop {
  flex: 1;
  min-height: 132px;
  flex-direction: column;
  border: 1.5px dashed #c7bee9;
  border-radius: 12px;
  background: #faf9ff;
  font-weight: 400;
  font-size: 13px;
  padding: 14px;
}
.drop > * {
  pointer-events: none;
}
.drop strong {
  font-size: 15px;
  font-weight: 500;
  color: var(--ink);
}
.drop span,
.drop svg {
  color: var(--accent);
}
.drop:hover,
.dragging {
  background: #f2efff;
  border-color: var(--accent);
}
.file {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}
.file span {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.file small {
  color: var(--muted);
}
</style>
