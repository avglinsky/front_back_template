const base = '/api/v1'

// Для каждого POST с телом { text } добавьте сюда пункт меню.
export const textActions = [
  { label: 'Статистика текста', url: base + '/text/analyze' },
]
export const uploadUrl = base + '/documents/upload'

export async function isOnline(): Promise<boolean> {
  try {
    const response = await fetch(base + '/health', { signal: AbortSignal.timeout(4000) })
    return response.ok && (await response.json()).status === 'ok'
  } catch {
    return false
  }
}

export function sendText(url: string, text: string) {
  return post(url, { text })
}

export function sendDocuments(files: File[]) {
  const data = new FormData()
  for (const file of files) data.append('files', file)
  return post(uploadUrl, data)
}

export interface ApiResponse {
  status: number
  duration: number
  body: string
}

export async function post(url: string, data: FormData | Record<string, unknown>): Promise<ApiResponse> {
  const start = performance.now()
  const response = await fetch(url, {
    method: 'POST',
    signal: AbortSignal.timeout(30000),
    ...(data instanceof FormData
      ? { body: data }
      : { body: JSON.stringify(data), headers: { 'Content-Type': 'application/json' } }),
  })
  const json = await response.json().catch(() => {
    if (response.ok) throw new Error('API вернул ответ в неожиданном формате. Ожидался JSON.')
    return null
  })
  if (!response.ok) {
    const detail = json?.detail
    if (typeof detail === 'string') throw new Error(detail)
    if (Array.isArray(detail)) throw new Error(detail.map((item) => item.msg).join('\n'))
    throw new Error('Ошибка API (' + response.status + '). Проверьте, запущен ли сервер.')
  }
  return {
    status: response.status,
    duration: Math.round(performance.now() - start),
    body: JSON.stringify(json, null, 2),
  }
}
